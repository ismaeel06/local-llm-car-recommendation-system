"""
LLM Client Abstraction
Provides unified interface for different local LLM backends
"""

import os
import subprocess
from abc import ABC, abstractmethod
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class BaseLLMClient(ABC):
    """Abstract base class for LLM clients"""
    
    @abstractmethod
    def generate(self, prompt: str, max_tokens: int = 512, temperature: float = 0.7) -> str:
        """Generate text from prompt"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the LLM backend is available"""
        pass


class OllamaClient(BaseLLMClient):
    """Client for Ollama LLM runtime"""
    
    def __init__(self, model: str = "phi3:mini"):
        self.model = model
        self.api_url = "http://localhost:11434/api/generate"
        self._check_ollama()
    
    def _check_ollama(self):
        """Check if Ollama is installed and model is available"""
        try:
            import requests
            # Try to connect to Ollama API
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [m.get('name', '') for m in models]
                if not any(self.model in name for name in model_names):
                    print(f"⚠️  Model {self.model} not found. Available models:")
                    for name in model_names:
                        print(f"  - {name}")
                    print(f"\nTo install: ollama pull {self.model}")
                    raise RuntimeError(f"Model {self.model} not available")
            else:
                raise RuntimeError("Ollama is not running")
                
        except ImportError:
            raise RuntimeError("requests library required. Install: pip install requests")
        except requests.exceptions.ConnectionError:
            raise RuntimeError(
                "Cannot connect to Ollama. Make sure Ollama is running.\n"
                "Install from https://ollama.ai"
            )
    
    def generate(self, prompt: str, max_tokens: int = 512, temperature: float = 0.7) -> str:
        """Generate text using Ollama API"""
        try:
            import requests
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }
            
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=300  # 5 minute timeout for local LLM inference
            )
            
            if response.status_code != 200:
                raise RuntimeError(f"Ollama API error: {response.status_code}")
            
            result = response.json()
            return result.get('response', '').strip()
            
        except requests.exceptions.Timeout:
            raise RuntimeError("Request timed out (90s). Model may be slow.")
        except requests.exceptions.ConnectionError:
            raise RuntimeError("Cannot connect to Ollama. Make sure it's running.")
        except Exception as e:
            raise RuntimeError(f"Ollama error: {str(e)}")
    
    def is_available(self) -> bool:
        """Check if Ollama is available"""
        try:
            import requests
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False


class LlamaCppClient(BaseLLMClient):
    """Client for llama-cpp-python"""
    
    def __init__(self, model_path: str, n_ctx: int = 2048):
        self.model_path = model_path
        self.n_ctx = n_ctx
        self.llm = None
        self._load_model()
    
    def _load_model(self):
        """Load GGUF model with llama-cpp-python"""
        try:
            from langchain_community.llms import LlamaCpp
            
            if not os.path.exists(self.model_path):
                raise FileNotFoundError(
                    f"Model file not found: {self.model_path}\n"
                    "Download a GGUF model and place it in models/ directory\n"
                    "Example: phi-3-mini-4k-instruct-q4.gguf"
                )
            
            print(f"Loading model from {self.model_path}...")
            print("⏳ This may take 10-30 seconds on first load...")
            
            self.llm = LlamaCpp(
                model_path=self.model_path,
                n_ctx=self.n_ctx,
                n_threads=4,  # Adjust based on CPU cores
                verbose=False
            )
            
            print("✅ Model loaded successfully")
            
        except ImportError:
            raise RuntimeError(
                "llama-cpp-python not installed.\n"
                "Install with: pip install llama-cpp-python"
            )
        except Exception as e:
            raise RuntimeError(f"Failed to load model: {str(e)}")
    
    def generate(self, prompt: str, max_tokens: int = 512, temperature: float = 0.7) -> str:
        """Generate text using llama.cpp"""
        if self.llm is None:
            raise RuntimeError("Model not loaded")
        
        try:
            # Configure generation parameters
            response = self.llm.invoke(
                prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                stop=["</s>", "###"]  # Common stop tokens
            )
            
            return response.strip()
            
        except Exception as e:
            raise RuntimeError(f"Generation failed: {str(e)}")
    
    def is_available(self) -> bool:
        """Check if llama.cpp is available"""
        return self.llm is not None


class MockLLMClient(BaseLLMClient):
    """Mock LLM for testing (returns canned responses)"""
    
    def __init__(self):
        self.call_count = 0
    
    def generate(self, prompt: str, max_tokens: int = 512, temperature: float = 0.7) -> str:
        """Return mock responses based on prompt type"""
        self.call_count += 1
        
        # Profile extraction mock
        if "JSON" in prompt or "profile" in prompt.lower():
            return '{"budget_max": 2000000, "fuel_preference": "Petrol", "transmission": "Automatic"}'
        
        # Explanation mock
        if "explain" in prompt.lower() or "recommendation" in prompt.lower():
            return (
                "**Toyota Corolla 2019** - Excellent choice for family use. "
                "Reliable, fuel-efficient, and well-maintained.\n\n"
                "**Pros**: Low mileage, good condition, trusted brand\n"
                "**Cons**: Slightly above budget"
            )
        
        # General chat mock
        return (
            "I can help you find the perfect car! "
            "Tell me about your budget, preferred features, and intended use."
        )
    
    def is_available(self) -> bool:
        """Mock is always available"""
        return True


def get_llm_client(backend: Optional[str] = None) -> BaseLLMClient:
    """
    Factory function to create LLM client based on configuration
    
    Args:
        backend: "ollama", "llamacpp", or "mock". If None, reads from env
    
    Returns:
        Configured LLM client
    """
    if backend is None:
        backend = os.getenv("LLM_BACKEND", "ollama").lower()
    
    print(f"Initializing LLM backend: {backend}")
    
    if backend == "ollama":
        model = os.getenv("MODEL_NAME", "phi3:mini")
        try:
            return OllamaClient(model=model)
        except RuntimeError as e:
            print(f"❌ Ollama initialization failed: {e}")
            print("Falling back to mock LLM for testing...")
            return MockLLMClient()
    
    elif backend == "llamacpp":
        model_path = os.getenv("MODEL_PATH", "models/phi-3-mini-4k-instruct-q4.gguf")
        n_ctx = int(os.getenv("N_CTX", "2048"))
        try:
            return LlamaCppClient(model_path=model_path, n_ctx=n_ctx)
        except RuntimeError as e:
            print(f"❌ llama.cpp initialization failed: {e}")
            print("Falling back to mock LLM for testing...")
            return MockLLMClient()
    
    elif backend == "mock":
        print("Using mock LLM (for testing only)")
        return MockLLMClient()
    
    else:
        raise ValueError(
            f"Unknown LLM backend: {backend}. "
            "Valid options: 'ollama', 'llamacpp', 'mock'"
        )


# Test the client
if __name__ == "__main__":
    print("=== LLM Client Test ===\n")
    
    # Try to get a client
    try:
        client = get_llm_client()
        
        if not client.is_available():
            print("❌ LLM client not available")
            exit(1)
        
        print("\n✅ LLM client initialized")
        print(f"Client type: {type(client).__name__}")
        
        # Test generation
        test_prompt = "Hello! Please introduce yourself in one sentence."
        print(f"\nTest prompt: {test_prompt}")
        print("\nGenerating response...")
        
        response = client.generate(test_prompt, max_tokens=100, temperature=0.7)
        
        print(f"\nResponse:\n{response}")
        print("\n✅ Test completed successfully")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        exit(1)
