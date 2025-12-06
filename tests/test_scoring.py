"""
Tests for recommendation engine
"""

import pytest
from backend.recommender import UserProfile, CarScorer


def test_user_profile_creation():
    """Test UserProfile dataclass"""
    profile = UserProfile()
    assert profile.budget_max is None
    assert profile.brand_pref == []
    assert profile.must_have == []


def test_user_profile_to_dict():
    """Test profile serialization"""
    profile = UserProfile(
        budget_max=2000000,
        fuel_preference="Petrol",
        transmission="Automatic"
    )
    
    data = profile.to_dict()
    assert data['budget_max'] == 2000000
    assert data['fuel_preference'] == "Petrol"
    assert data['transmission'] == "Automatic"


def test_user_profile_from_dict():
    """Test profile deserialization"""
    data = {
        'budget_max': 3000000,
        'fuel_preference': "Diesel",
        'brand_pref': ["Toyota", "Honda"]
    }
    
    profile = UserProfile.from_dict(data)
    assert profile.budget_max == 3000000
    assert profile.fuel_preference == "Diesel"
    assert len(profile.brand_pref) == 2


def test_price_scoring_within_budget():
    """Test price scoring for cars within budget"""
    scorer = CarScorer()
    
    car = {'price': 1500000}
    profile = UserProfile(budget_max=2000000)
    
    score, _ = scorer.score(car, profile)
    assert score > 0.5  # Should be good score


def test_price_scoring_over_budget():
    """Test price scoring for cars over budget"""
    scorer = CarScorer()
    
    car = {'price': 2500000}
    profile = UserProfile(budget_max=2000000)
    
    score, _ = scorer.score(car, profile)
    assert score < 0.8  # Should be penalized


def test_fuel_matching():
    """Test fuel type matching"""
    scorer = CarScorer()
    
    car = {'fuel_type': 'Petrol', 'price': 1000000, 'age': 5, 'kms_driven': 50000, 'transmission': 'Manual'}
    profile = UserProfile(fuel_preference='Petrol')
    
    _, breakdown = scorer.score(car, profile)
    assert breakdown['fuel_match'] == 1.0


def test_fuel_mismatch():
    """Test fuel type mismatch"""
    scorer = CarScorer()
    
    car = {'fuel_type': 'Diesel', 'price': 1000000, 'age': 5, 'kms_driven': 50000, 'transmission': 'Manual'}
    profile = UserProfile(fuel_preference='Petrol')
    
    _, breakdown = scorer.score(car, profile)
    assert breakdown['fuel_match'] < 1.0


def test_transmission_matching():
    """Test transmission matching"""
    scorer = CarScorer()
    
    car = {'transmission': 'Automatic', 'price': 1000000, 'age': 5, 'kms_driven': 50000, 'fuel_type': 'Petrol'}
    profile = UserProfile(transmission='Automatic')
    
    _, breakdown = scorer.score(car, profile)
    assert breakdown['transmission_match'] == 1.0


def test_age_scoring():
    """Test age-based scoring"""
    scorer = CarScorer()
    
    # New car
    car_new = {'age': 2, 'price': 1000000, 'kms_driven': 10000, 'fuel_type': 'Petrol', 'transmission': 'Manual'}
    score_new, _ = scorer.score(car_new, UserProfile())
    
    # Old car
    car_old = {'age': 15, 'price': 1000000, 'kms_driven': 150000, 'fuel_type': 'Petrol', 'transmission': 'Manual'}
    score_old, _ = scorer.score(car_old, UserProfile())
    
    assert score_new > score_old


def test_mileage_scoring():
    """Test mileage-based scoring"""
    scorer = CarScorer()
    
    # Low mileage
    car_low = {'age': 5, 'price': 1000000, 'kms_driven': 20000, 'fuel_type': 'Petrol', 'transmission': 'Manual'}
    score_low, _ = scorer.score(car_low, UserProfile())
    
    # High mileage
    car_high = {'age': 5, 'price': 1000000, 'kms_driven': 200000, 'fuel_type': 'Petrol', 'transmission': 'Manual'}
    score_high, _ = scorer.score(car_high, UserProfile())
    
    assert score_low > score_high


def test_complete_scoring():
    """Test complete scoring with all fields"""
    scorer = CarScorer()
    
    car = {
        'price': 1800000,
        'age': 3,
        'kms_driven': 40000,
        'fuel_type': 'Petrol',
        'transmission': 'Automatic',
        'features': 'ABS, Air Bags, Power Steering'
    }
    
    profile = UserProfile(
        budget_max=2000000,
        fuel_preference='Petrol',
        transmission='Automatic'
    )
    
    score, breakdown = scorer.score(car, profile)
    
    assert 0 <= score <= 1  # Score should be normalized
    assert len(breakdown) == 6  # Should have all score components
    assert all(0 <= v <= 1 for v in breakdown.values())  # All components normalized


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
