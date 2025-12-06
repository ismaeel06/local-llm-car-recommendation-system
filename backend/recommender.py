"""
Recommendation Engine
Handles profile extraction, car search, and deterministic scoring
"""

import json
import sqlite3
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict


@dataclass
class UserProfile:
    """Structured user preferences"""
    budget_min: Optional[float] = None
    budget_max: Optional[float] = None
    use_case: Optional[str] = None  # family, business, city, highway
    fuel_preference: Optional[str] = None  # Petrol, Diesel, CNG, Hybrid
    transmission: Optional[str] = None  # Manual, Automatic
    seats: Optional[int] = None
    parking_constraint: Optional[str] = None
    mileage_priority: Optional[str] = None  # low, high
    brand_pref: List[str] = None
    must_have: List[str] = None
    region: Optional[str] = None
    
    def __post_init__(self):
        if self.brand_pref is None:
            self.brand_pref = []
        if self.must_have is None:
            self.must_have = []
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'UserProfile':
        """Create from dictionary"""
        return cls(**{k: v for k, v in data.items() if k in cls.__annotations__})


class ProfileExtractor:
    """Extracts structured profile from user messages using LLM"""
    
    def __init__(self, llm_client):
        self.llm = llm_client
    
    def extract(self, user_message: str, current_profile: UserProfile) -> UserProfile:
        """
        Extract and update profile from user message
        
        Args:
            user_message: User's latest message
            current_profile: Current profile state
        
        Returns:
            Updated profile
        """
        prompt = self._build_extraction_prompt(user_message, current_profile)
        
        try:
            response = self.llm.generate(prompt, max_tokens=300, temperature=0.3)
            updated_data = self._parse_json_response(response)
            
            if updated_data:
                import sys
                print(f"\n[EXTRACTION] Source: LLM", file=sys.stderr)
                print(f"[EXTRACTION] Raw LLM Response: {response[:200]}", file=sys.stderr)
                print(f"[EXTRACTION] Parsed: {updated_data}", file=sys.stderr)
            else:
                import sys
                print(f"\n[EXTRACTION] Source: LLM → Empty result, using rule-based fallback", file=sys.stderr)
                updated_data = self._extract_rules_based(user_message)
                print(f"[EXTRACTION] Rule-based result: {updated_data}", file=sys.stderr)
            
        except Exception as e:
            # On LLM error, use fallback rule-based extraction
            import sys
            print(f"\n[EXTRACTION] Source: LLM failed ({str(e)[:50]}), using rule-based fallback", file=sys.stderr)
            updated_data = self._extract_rules_based(user_message)
            print(f"[EXTRACTION] Rule-based result: {updated_data}", file=sys.stderr)
        
        # If LLM extraction was empty, try rule-based as fallback
        if not updated_data:
            updated_data = self._extract_rules_based(user_message)
        
        # FILL IN MISSING FIELDS from rule-based extraction (LLM often misses things)
        rules_extracted = self._extract_rules_based(user_message)
        import sys
        for field in ['budget_min', 'budget_max', 'fuel_preference', 'transmission', 'seats', 'use_case']:
            if (field not in updated_data or updated_data.get(field) is None) and rules_extracted.get(field):
                updated_data[field] = rules_extracted[field]
                print(f"[EXTRACTION] Filled missing '{field}' from rule-based: {rules_extracted[field]}", file=sys.stderr)
        
        # Merge with current profile - ONLY update fields that were explicitly mentioned (not null)
        profile_dict = current_profile.to_dict()
        for key, value in updated_data.items():
            # Only update if the extracted value is NOT null/empty
            if value is not None and value != "" and value != []:
                profile_dict[key] = value
                # Don't override with None, keep existing value
        
        return UserProfile.from_dict(profile_dict)
    
    def _extract_rules_based(self, message: str) -> Dict:
        """Rule-based extraction as fallback"""
        extracted = {}
        msg_lower = message.lower()
        
        # Budget extraction - FIXED: Check for million/lac BEFORE multiplying
        budget_patterns = [
            # Between/Range patterns - HIGHEST PRIORITY (must be first to catch ranges)
            (r'between\s+([\d.]+)\s+(?:and|to)\s+([\d.]+)\s+(?:lac|lakh|lakhs)', 'range', 100000),
            (r'between\s+([\d.]+)\s+(?:and|to)\s+([\d.]+)\s+(?:million|m)\b', 'range', 1000000),
            (r'from\s+([\d.]+)\s+(?:to|upto)\s+([\d.]+)\s+(?:lac|lakh|lakhs)', 'range', 100000),
            (r'from\s+([\d.]+)\s+(?:to|upto)\s+([\d.]+)\s+(?:million|m)\b', 'range', 1000000),
            
            # Above/Over patterns
            (r'above\s+([\d.]+)\s*(?:million|m)\b', 'min', 1000000),
            (r'over\s+([\d.]+)\s*(?:million|m)\b', 'min', 1000000),
            (r'more than\s+([\d.]+)\s*(?:million|m)\b', 'min', 1000000),
            (r'at least\s+([\d.]+)\s*(?:million|m)\b', 'min', 1000000),
            (r'above\s+([\d.]+)\s*(?:lac|lakh|lakhs)\b', 'min', 100000),
            (r'over\s+([\d.]+)\s*(?:lac|lakh|lakhs)\b', 'min', 100000),
            
            # Under/Below patterns
            (r'under\s+([\d.]+)\s*(?:million|m)\b', 'max', 1000000),
            (r'below\s+([\d.]+)\s*(?:million|m)\b', 'max', 1000000),
            (r'up to\s+([\d.]+)\s*(?:million|m)\b', 'max', 1000000),
            (r'upto\s+([\d.]+)\s*(?:million|m)\b', 'max', 1000000),
            (r'within\s+([\d.]+)\s*(?:million|m)\b', 'max', 1000000),
            (r'under\s+([\d.]+)\s*(?:lac|lakh|lakhs)\b', 'max', 100000),
            (r'below\s+([\d.]+)\s*(?:lac|lakh|lakhs)\b', 'max', 100000),
            (r'up to\s+([\d.]+)\s*(?:lac|lakh|lakhs)\b', 'max', 100000),
            (r'upto\s+([\d.]+)\s*(?:lac|lakh|lakhs)\b', 'max', 100000),
        ]
        
        for pattern, pattern_type, multiplier in budget_patterns:
            match = re.search(pattern, msg_lower)
            if match:
                try:
                    if pattern_type == 'min':
                        amount = float(match.group(1)) * multiplier
                        extracted['budget_min'] = int(amount)
                        break
                    elif pattern_type == 'max':
                        amount = float(match.group(1)) * multiplier
                        extracted['budget_max'] = int(amount)
                        break
                    elif pattern_type == 'range':
                        min_amt = float(match.group(1)) * multiplier
                        max_amt = float(match.group(2)) * multiplier
                        extracted['budget_min'] = int(min_amt)
                        extracted['budget_max'] = int(max_amt)
                        break
                except (ValueError, IndexError):
                    pass
        
        # Number of seats
        seats_patterns = [
            r'(\d)\s*seater',
            r'(\d)\s*seat',
            r'seats?\s*(?:for|=)?\s*(\d)',
            r'(\d)\s*passenger',
        ]
        
        for pattern in seats_patterns:
            match = re.search(pattern, msg_lower)
            if match:
                try:
                    seats = int(match.group(1))
                    if 1 <= seats <= 9:  # Reasonable seat count
                        extracted['seats'] = seats
                        break
                except (ValueError, IndexError):
                    pass
        
        # Fuel preference
        if 'petrol' in msg_lower:
            extracted['fuel_preference'] = 'Petrol'
        elif 'diesel' in msg_lower:
            extracted['fuel_preference'] = 'Diesel'
        elif 'hybrid' in msg_lower:
            extracted['fuel_preference'] = 'Hybrid'
        elif 'electric' in msg_lower:
            extracted['fuel_preference'] = 'Electric'
        elif 'cng' in msg_lower:
            extracted['fuel_preference'] = 'CNG'
        
        # Transmission
        if 'automatic' in msg_lower or 'auto' in msg_lower:
            extracted['transmission'] = 'Automatic'
        elif 'manual' in msg_lower:
            extracted['transmission'] = 'Manual'
        
        # Use case
        if 'family' in msg_lower:
            extracted['use_case'] = 'family'
        elif 'city' in msg_lower or 'urban' in msg_lower:
            extracted['use_case'] = 'city'
        elif 'highway' in msg_lower or 'highway' in msg_lower:
            extracted['use_case'] = 'highway'
        elif 'business' in msg_lower:
            extracted['use_case'] = 'business'
        elif 'commut' in msg_lower or 'daily' in msg_lower:
            extracted['use_case'] = 'daily'
        
        return extracted
    
    def _build_extraction_prompt(self, message: str, profile: UserProfile) -> str:
        """Build prompt for profile extraction - extract ALL preferences"""
        
        current_profile_str = f"""CURRENT USER PROFILE (already extracted):
- Budget: {profile.budget_min and f'min {profile.budget_min/100000:.0f} lac' or 'not set'} to {profile.budget_max and f'{profile.budget_max/100000:.0f} lac' or 'not set'}
- Fuel: {profile.fuel_preference or 'not set'}
- Transmission: {profile.transmission or 'not set'}
- Use Case: {profile.use_case or 'not set'}
- Seats: {profile.seats or 'not set'}

CRITICAL: You MUST only extract preferences that are EXPLICITLY MENTIONED in the NEW message.
DO NOT GUESS. DO NOT INFER. DO NOT MAKE UP VALUES.
If something is not mentioned, return null - do not hallucinate numbers or values.
"""
        
        prompt = f"""TASK: Extract NEW car preferences from message. Return ONLY JSON object with ALL 6 fields. The user may write in any language.

{current_profile_str}

USER MESSAGE: "{message}"

EXTRACT 6 FIELDS - ONLY if EXPLICITLY mentioned in this message:
1. budget_min: Number in PKR if user says "above/over/at least" OR first number in "between X and Y" range
2. budget_max: Number in PKR if user says "under/below/up to" OR second number in "between X and Y" range  
3. fuel_preference: ONLY if user mentions petrol/diesel/hybrid/cng - return null otherwise
4. transmission: ONLY if user mentions automatic/manual - return null otherwise
5. seats: ONLY if user mentions "seater" or number of seats - return null otherwise
6. use_case: ONLY if user mentions family/city/highway/business/commute - return null otherwise

CONVERSION RULES (apply ONLY if mentioned):
- "X million" or "X m" → X*1000000
- "X lac", "X lakh", "X lakhs", "X l" → X*100000
- "petrol" → "Petrol", "diesel" → "Diesel", "hybrid" → "Hybrid", "cng" → "CNG"
- "automatic"/"auto" → "Automatic", "manual" → "Manual"

CRITICAL RULES FOR BUDGET:
- "above/over/at least X" → budget_min = X
- "under/below/up to X" → budget_max = X
- "between X and Y" or "from X to Y" → budget_min = X AND budget_max = Y (BOTH fields!)
- If message contains word "family" (in any language) → MUST set use_case to "family"
- NEVER HALLUCINATE VALUES. If not mentioned, return null.
- Always convert "between" to BOTH budget_min and budget_max

OUTPUT: Valid JSON with all 6 fields (use null for anything NOT mentioned):
{{"budget_min": <number or null>, "budget_max": <number or null>, "fuel_preference": <string or null>, "transmission": <string or null>, "seats": <number or null>, "use_case": <string or null>}}

EXAMPLES:

Message: "I want petrol family car manual"
✓ Mentioned: petrol, family, manual
✗ NOT mentioned: budget, seats
Output: {{"budget_min": null, "budget_max": null, "fuel_preference": "Petrol", "transmission": "Manual", "seats": null, "use_case": "family"}}

Message: "show me cars"
✓ Mentioned: nothing about preferences
Output: {{"budget_min": null, "budget_max": null, "fuel_preference": null, "transmission": null, "seats": null, "use_case": null}}

Message: "under 2 million petrol family automatic"
✓ Mentioned: budget (under 2 million), petrol, family, automatic
✗ NOT mentioned: seats, min budget
Output: {{"budget_min": null, "budget_max": 2000000, "fuel_preference": "Petrol", "transmission": "Automatic", "seats": null, "use_case": "family"}}

Message: "between 30 and 40 lakhs"
✓ Mentioned: budget range (30-40 lakhs)
✗ NOT mentioned: fuel, transmission, seats, use_case
Output: {{"budget_min": 3000000, "budget_max": 4000000, "fuel_preference": null, "transmission": null, "seats": null, "use_case": null}}

Message: "my budget is between 40 and 50 lakhs"
✓ Mentioned: budget range (40-50 lakhs) - BETWEEN means BOTH min AND max
✗ NOT mentioned: fuel, transmission, seats, use_case
Output: {{"budget_min": 4000000, "budget_max": 5000000, "fuel_preference": null, "transmission": null, "seats": null, "use_case": null}}

Message: "I want a petrol family car with manual transmission between 40 and 50 lakhs"
✓ Mentioned: petrol, family, manual, budget (40-50 lakhs)
✗ NOT mentioned: seats
Output: {{"budget_min": 4000000, "budget_max": 5000000, "fuel_preference": "Petrol", "transmission": "Manual", "seats": null, "use_case": "family"}}

Message: "I need a 7 seater"
✓ Mentioned: seats (7)
✗ NOT mentioned: budget, fuel, transmission, use_case
Output: {{"budget_min": null, "budget_max": null, "fuel_preference": null, "transmission": null, "seats": 7, "use_case": null}}

Message: "my budget is 25 lac family manual"
✓ Mentioned: budget (25 lac), family, manual
✗ NOT mentioned: fuel, seats, min budget
Output: {{"budget_min": null, "budget_max": 2500000, "fuel_preference": null, "transmission": "Manual", "seats": null, "use_case": "family"}}

REMEMBER: If you're not 100% sure a value was mentioned, return null instead.
ONLY output the JSON object, nothing else:"""
        
        return prompt
    
    def _parse_json_response(self, response: str) -> Dict:
        """Parse JSON from LLM response"""
        # Clean up the response
        response = response.strip()
        
        # Try to extract JSON from response
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            try:
                parsed = json.loads(json_str)
                # Ensure budget values are integers
                if 'budget_min' in parsed and parsed['budget_min'] is not None:
                    try:
                        parsed['budget_min'] = int(float(parsed['budget_min']))
                    except (ValueError, TypeError):
                        parsed['budget_min'] = None
                if 'budget_max' in parsed and parsed['budget_max'] is not None:
                    try:
                        parsed['budget_max'] = int(float(parsed['budget_max']))
                    except (ValueError, TypeError):
                        parsed['budget_max'] = None
                return parsed
            except json.JSONDecodeError:
                pass
        
        # Fallback: return empty dict
        return {}


class CarSearcher:
    """Searches SQLite database using deterministic SQL queries"""
    
    def __init__(self, db_path: str = "data/cars.sqlite"):
        self.db_path = db_path
    
    def search(self, profile: UserProfile, limit: int = 10) -> List[Dict]:
        """
        Search for cars matching profile
        
        Args:
            profile: User profile with preferences
            limit: Maximum number of results
        
        Returns:
            List of matching car dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        
        query, params = self._build_sql_query(profile, limit)
        
        cursor = conn.cursor()
        cursor.execute(query, params)
        
        results = []
        for row in cursor.fetchall():
            results.append(dict(row))
        
        conn.close()
        
        return results
    
    def _build_sql_query(self, profile: UserProfile, limit: int) -> Tuple[str, List]:
        """
        Build SQL query from profile (deterministic, no LLM)
        
        Returns:
            (query_string, parameters)
        """
        conditions = []
        params = []
        
        # Price filter
        if profile.budget_min is not None:
            conditions.append("price >= ?")
            params.append(profile.budget_min)
        
        if profile.budget_max is not None:
            conditions.append("price <= ?")
            params.append(profile.budget_max)
        
        # Fuel type
        if profile.fuel_preference:
            conditions.append("fuel_type = ?")
            params.append(profile.fuel_preference)
        
        # Transmission
        if profile.transmission:
            conditions.append("transmission = ?")
            params.append(profile.transmission)
        
        # Brand preference
        if profile.brand_pref:
            brand_conditions = " OR ".join(["make = ?" for _ in profile.brand_pref])
            conditions.append(f"({brand_conditions})")
            params.extend(profile.brand_pref)
        
        # Region/City
        if profile.region:
            conditions.append("(registration_city LIKE ? OR seller_location LIKE ?)")
            params.extend([f"%{profile.region}%", f"%{profile.region}%"])
        
        # Build query
        query = "SELECT * FROM cars"
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        # Sort by price (ascending) and year (descending)
        query += " ORDER BY price ASC, year DESC"
        query += f" LIMIT {limit}"
        
        return query, params


class CarScorer:
    """Deterministic scoring based on profile match"""
    
    def score(self, car: Dict, profile: UserProfile) -> Tuple[float, Dict]:
        """
        Score a car based on profile match
        
        Args:
            car: Car dictionary from database
            profile: User profile
        
        Returns:
            (total_score, score_breakdown)
        """
        scores = {}
        weights = {
            'price_fit': 0.35,
            'age_score': 0.15,
            'km_score': 0.15,
            'fuel_match': 0.15,
            'transmission_match': 0.10,
            'feature_match': 0.10
        }
        
        # Price fit (0-1)
        scores['price_fit'] = self._score_price(car, profile)
        
        # Age score (0-1, newer is better)
        scores['age_score'] = self._score_age(car)
        
        # Mileage score (0-1, lower is better)
        scores['km_score'] = self._score_mileage(car)
        
        # Fuel match (0 or 1)
        scores['fuel_match'] = self._score_fuel(car, profile)
        
        # Transmission match (0 or 1)
        scores['transmission_match'] = self._score_transmission(car, profile)
        
        # Feature match (0-1)
        scores['feature_match'] = self._score_features(car, profile)
        
        # Weighted total
        total = sum(scores[k] * weights[k] for k in weights.keys())
        
        return total, scores
    
    def _score_price(self, car: Dict, profile: UserProfile) -> float:
        """Score based on price fit to budget"""
        price = car.get('price', 0)
        
        if profile.budget_max is None:
            return 1.0  # No budget constraint
        
        if price <= profile.budget_max:
            # Reward cars that are closer to budget (assuming user wants value)
            return 0.7 + (price / profile.budget_max) * 0.3
        else:
            # Penalize over-budget
            overage = (price - profile.budget_max) / profile.budget_max
            return max(0, 1.0 - overage)
    
    def _score_age(self, car: Dict) -> float:
        """Score based on car age (newer is better)"""
        age = car.get('age', 20)
        
        if age <= 3:
            return 1.0
        elif age <= 7:
            return 0.8
        elif age <= 12:
            return 0.5
        else:
            return max(0.2, 1.0 - (age / 30))
    
    def _score_mileage(self, car: Dict) -> float:
        """Score based on mileage (lower is better)"""
        kms = car.get('kms_driven', 0)
        
        if kms <= 30000:
            return 1.0
        elif kms <= 60000:
            return 0.9
        elif kms <= 100000:
            return 0.7
        elif kms <= 150000:
            return 0.5
        else:
            return max(0.2, 1.0 - (kms / 300000))
    
    def _score_fuel(self, car: Dict, profile: UserProfile) -> float:
        """Score based on fuel type match"""
        if profile.fuel_preference is None:
            return 0.8  # Neutral if no preference
        
        return 1.0 if car.get('fuel_type') == profile.fuel_preference else 0.3
    
    def _score_transmission(self, car: Dict, profile: UserProfile) -> float:
        """Score based on transmission match"""
        if profile.transmission is None:
            return 0.8  # Neutral if no preference
        
        return 1.0 if car.get('transmission') == profile.transmission else 0.3
    
    def _score_features(self, car: Dict, profile: UserProfile) -> float:
        """Score based on must-have features"""
        if not profile.must_have:
            return 0.8  # Neutral if no must-haves
        
        car_features = car.get('features', '').lower()
        
        matches = sum(1 for feature in profile.must_have if feature.lower() in car_features)
        
        return matches / len(profile.must_have) if profile.must_have else 0.8


class RecommendationEngine:
    """Main recommendation engine orchestrating all components"""
    
    def __init__(self, llm_client, db_path: str = "data/cars.sqlite"):
        self.extractor = ProfileExtractor(llm_client)
        self.searcher = CarSearcher(db_path)
        self.scorer = CarScorer()
        self.llm = llm_client
    
    def update_profile(self, message: str, current_profile: UserProfile) -> UserProfile:
        """Update user profile from message"""
        return self.extractor.extract(message, current_profile)
    
    def get_recommendations(
        self,
        profile: UserProfile,
        top_k: int = 3
    ) -> List[Tuple[Dict, float, Dict]]:
        """
        Get top-k car recommendations
        
        Args:
            profile: User profile
            top_k: Number of recommendations
        
        Returns:
            List of (car, score, score_breakdown) tuples
        """
        # Search for candidates
        candidates = self.searcher.search(profile, limit=20)
        
        if not candidates:
            return []
        
        # Score all candidates
        scored = []
        for car in candidates:
            score, breakdown = self.scorer.score(car, profile)
            scored.append((car, score, breakdown))
        
        # Sort by score (descending)
        scored.sort(key=lambda x: x[1], reverse=True)
        
        return scored[:top_k]
    
    def generate_dynamic_response(self, profile: UserProfile, user_message: str) -> str:
        """Generate LLM-based response asking for missing profile information"""
        profile_dict = profile.to_dict()
        
        # Check what's missing
        missing = []
        if not profile_dict.get('budget_max'):
            missing.append('budget')
        if not profile_dict.get('use_case'):
            missing.append('use case (family/city/highway/business)')
        if not profile_dict.get('fuel_preference'):
            missing.append('fuel preference')
        
        if not missing:
            return None  # All critical info available
        
        # Build current info summary for context
        current_info = []
        if profile_dict.get('fuel_preference'):
            current_info.append(profile_dict['fuel_preference'])
        if profile_dict.get('transmission'):
            current_info.append(profile_dict['transmission'])
        if profile_dict.get('seats'):
            current_info.append(f"{profile_dict['seats']} seater")
        
        current_str = ", ".join(current_info) if current_info else "some details"
        missing_str = ", ".join(missing)
        
        prompt = "You are a helpful car recommendation assistant in Pakistan.\n\n"
        prompt += f"User said: \"{user_message}\"\n"
        prompt += f"You understood: {current_str}\n"
        prompt += f"Need to ask about: {missing_str}\n\n"
        prompt += "IMPORTANT: Always respond in ENGLISH ONLY. Never use Urdu or any other language.\n\n"
        prompt += "Write a SHORT, FRIENDLY response (max 2 sentences) in Pakistani context that:\n"
        prompt += "1. Acknowledges what you understood\n"
        prompt += "2. Asks for missing information in a natural, conversational way using PKR currency\n"
        prompt += "3. Gives them a quick example with relevant Pakistani car price ranges\n\n"
        prompt += "Be casual and helpful, use Pakistani currency (PKR, million, lac). Examples:\n"
        prompt += "- \"Got it! You want a Petrol car. What's your budget range in PKR? Maybe 'under 20 lac' or 'between 15 to 25 lac'?\"\n"
        prompt += "- \"Cool, Manual transmission! For family use in Pakistan, what budget are you looking at? Like 'under 30 lac' or 'around 25 lac'?\"\n"
        prompt += "- \"Perfect! You need a family car. What's your budget? In Pakistan, family cars typically range from 15 to 50 lac depending on features.\"\n\n"
        prompt += "Use PKR currency terminology. RESPOND IN ENGLISH ONLY (2 sentences max):"
        
        try:
            response = self.llm.generate(prompt, max_tokens=120, temperature=0.8)
            return response.strip()
        except Exception as e:
            # If LLM fails, return None and let app use fallback
            import sys
            print(f"[DYNAMIC_RESPONSE] LLM failed: {str(e)[:50]}", file=sys.stderr)
            return None
    
    def generate_explanation(self, car: Dict, profile: UserProfile, score_breakdown: Dict) -> str:
        """Generate natural language explanation for recommendation"""
        # Pre-format all values to avoid f-string syntax issues
        budget_str = f"{profile.budget_max:,.0f} PKR" if profile.budget_max else "Not specified"
        fuel_str = profile.fuel_preference or "No preference"
        trans_str = profile.transmission or "No preference"
        use_str = profile.use_case or "General"
        
        # Format car details
        car_year = car.get('year', 'Unknown')
        car_make = car.get('make', 'Unknown')
        car_model = car.get('model', 'Unknown')
        car_price = f"{car.get('price', 0):,.0f}"
        car_kms = f"{car.get('kms_driven', 0):,}"
        car_fuel = car.get('fuel_type', 'Unknown')
        car_trans = car.get('transmission', 'Unknown')
        car_location = car.get('seller_location', 'Unknown')
        
        # Format score breakdown
        price_fit = f"{score_breakdown.get('price_fit', 0):.2f}"
        age_score = f"{score_breakdown.get('age_score', 0):.2f}"
        km_score = f"{score_breakdown.get('km_score', 0):.2f}"
        
        prompt = "You are a helpful car buying assistant. Explain why this car is recommended.\n\n"
        prompt += f"Car Details:\n"
        prompt += f"- {car_year} {car_make} {car_model}\n"
        prompt += f"- Price: {car_price} PKR\n"
        prompt += f"- Mileage: {car_kms} km\n"
        prompt += f"- Fuel: {car_fuel}\n"
        prompt += f"- Transmission: {car_trans}\n"
        prompt += f"- Location: {car_location}\n\n"
        prompt += f"User Preferences:\n"
        prompt += f"- Budget: {budget_str}\n"
        prompt += f"- Fuel: {fuel_str}\n"
        prompt += f"- Transmission: {trans_str}\n"
        prompt += f"- Use: {use_str}\n\n"
        prompt += f"Scoring Breakdown:\n"
        prompt += f"- Price fit: {price_fit}\n"
        prompt += f"- Age score: {age_score}\n"
        prompt += f"- Mileage score: {km_score}\n\n"
        prompt += "Provide:\n"
        prompt += "1. Brief description (1 sentence)\n"
        prompt += "2. 2-3 pros (bullet points)\n"
        prompt += "3. 1-2 cons or considerations (bullet points)\n\n"
        prompt += "Keep it concise and helpful."
        
        try:
            explanation = self.llm.generate(prompt, max_tokens=300, temperature=0.7)
            return explanation
        except:
            # Fallback: template-based explanation
            return self._template_explanation(car, profile, score_breakdown)
    
    def _template_explanation(self, car: Dict, profile: UserProfile, score_breakdown: Dict) -> str:
        """Fallback template-based explanation"""
        pros = []
        cons = []
        
        if score_breakdown['price_fit'] > 0.8:
            pros.append("Well within your budget")
        if score_breakdown['age_score'] > 0.8:
            pros.append("Relatively new car")
        if score_breakdown['km_score'] > 0.7:
            pros.append("Low mileage for the year")
        if score_breakdown['fuel_match'] > 0.9:
            pros.append(f"Matches your fuel preference ({profile.fuel_preference})")
        
        if score_breakdown['age_score'] < 0.5:
            cons.append("Older model, check condition carefully")
        if score_breakdown['km_score'] < 0.5:
            cons.append("Higher mileage, may need maintenance soon")
        
        # Format car details separately
        car_year = car.get('year', 'Unknown')
        car_make = car.get('make', 'Unknown')
        car_model = car.get('model', 'Unknown')
        car_price = f"{car.get('price', 0):,.0f}"
        
        explanation = f"**{car_year} {car_make} {car_model}** - {car_price} PKR\n\n"
        
        if pros:
            explanation += "**Pros:**\n" + "\n".join(f"- {p}" for p in pros) + "\n\n"
        
        if cons:
            explanation += "**Considerations:**\n" + "\n".join(f"- {c}" for c in cons)
        
        return explanation


# Test the engine
if __name__ == "__main__":
    print("=== Recommendation Engine Test ===\n")
    
    # Test profile extraction
    profile = UserProfile()
    print(f"Initial profile: {profile.to_dict()}\n")
    
    # Test search
    searcher = CarSearcher()
    test_profile = UserProfile(budget_max=2000000, fuel_preference="Petrol", transmission="Automatic")
    
    print(f"Searching with profile: {test_profile.to_dict()}\n")
    results = searcher.search(test_profile, limit=5)
    
    print(f"Found {len(results)} cars:\n")
    for car in results[:3]:
        print(f"- {car['year']} {car['make']} {car['model']} - {car['price']:,.0f} PKR")
    
    # Test scoring
    scorer = CarScorer()
    if results:
        car = results[0]
        score, breakdown = scorer.score(car, test_profile)
        print(f"\nScore breakdown for {car['make']} {car['model']}:")
        print(f"Total score: {score:.3f}")
        for key, value in breakdown.items():
            print(f"  {key}: {value:.3f}")
    
    print("\n✅ Test completed")
