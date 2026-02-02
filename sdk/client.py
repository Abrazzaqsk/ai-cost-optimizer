#!/usr/bin/env python3
"""
AI Cost Optimizer SDK
Easy integration for automatic cost tracking and optimization of AI API calls.
"""

import os
import requests
from typing import Optional, Dict, Any, Callable
from functools import wraps
import time


class CostOptimizerClient:
    """Client for integrating cost optimization into your application."""
    
    def __init__(self, 
                 api_url: str = "http://localhost:5000",
                 enable_cache: bool = True,
                 auto_optimize: bool = True,
                 alert_callback: Optional[Callable] = None):
        """
        Initialize the cost optimizer client.
        
        Args:
            api_url: URL of the cost optimizer server
            enable_cache: Enable response caching
            auto_optimize: Automatically suggest cheaper alternatives
            alert_callback: Function to call when alerts are triggered
        """
        self.api_url = api_url.rstrip('/')
        self.enable_cache = enable_cache
        self.auto_optimize = auto_optimize
        self.alert_callback = alert_callback
    
    def track_call(self, 
                   prompt: str,
                   model: str,
                   input_tokens: int,
                   output_tokens: int) -> Dict[str, Any]:
        """
        Track an API call and get optimization suggestions.
        
        Args:
            prompt: The input prompt
            model: Model used
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            
        Returns:
            Dictionary with cost info and suggestions
        """
        try:
            response = requests.post(
                f"{self.api_url}/api/track",
                json={
                    'prompt': prompt,
                    'model': model,
                    'input_tokens': input_tokens,
                    'output_tokens': output_tokens,
                    'enable_cache': self.enable_cache
                },
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Print optimization suggestions
                if self.auto_optimize and data.get('alternatives'):
                    print(f"\n💡 Cost Optimization Suggestions for {model}:")
                    for alt in data['alternatives'][:2]:
                        print(f"  • {alt['model']}: {alt['cost_savings']:.0f}% savings")
                        print(f"    {alt['recommendation']}")
                
                return data
            else:
                return {'error': f"Server returned {response.status_code}"}
                
        except requests.RequestException as e:
            return {'error': str(e)}
    
    def get_cached_response(self, prompt: str, model: str) -> Optional[str]:
        """
        Check if a response is cached.
        
        Args:
            prompt: The input prompt
            model: Model to check
            
        Returns:
            Cached response or None
        """
        # This would be implemented by checking with the cache server
        # For now, return None (not implemented in this version)
        return None


def track_ai_call(model: str, optimizer: Optional[CostOptimizerClient] = None):
    """
    Decorator to automatically track AI API calls.
    
    Usage:
        @track_ai_call(model="gpt-4")
        def my_ai_function(prompt):
            return call_openai(prompt)
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            
            # Extract prompt from args or kwargs
            prompt = args[0] if args else kwargs.get('prompt', '')
            
            # Call the original function
            result = func(*args, **kwargs)
            
            # Track the call if optimizer is provided
            if optimizer:
                # Extract token counts from result if available
                input_tokens = getattr(result, 'usage', {}).get('prompt_tokens', 0)
                output_tokens = getattr(result, 'usage', {}).get('completion_tokens', 0)
                
                optimizer.track_call(
                    prompt=str(prompt)[:500],
                    model=model,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens
                )
            
            return result
        
        return wrapper
    return decorator


# OpenAI Integration
class OpenAIOptimizer:
    """Wrapper for OpenAI API with automatic cost optimization."""
    
    def __init__(self, openai_client, optimizer: CostOptimizerClient):
        """
        Initialize with OpenAI client and optimizer.
        
        Args:
            openai_client: OpenAI client instance
            optimizer: CostOptimizerClient instance
        """
        self.client = openai_client
        self.optimizer = optimizer
    
    def chat_completion(self, model: str, messages: list, **kwargs):
        """
        Create chat completion with automatic tracking.
        
        Args:
            model: Model to use
            messages: Chat messages
            **kwargs: Additional arguments for OpenAI API
            
        Returns:
            OpenAI response
        """
        # Extract prompt
        prompt = ' '.join([m.get('content', '') for m in messages])
        
        # Check cache first
        cached = self.optimizer.get_cached_response(prompt, model)
        if cached:
            print("✅ Cache hit! Returning cached response.")
            # Return cached response in OpenAI format
            return self._format_cached_response(cached)
        
        # Make API call
        response = self.client.chat.completions.create(
            model=model,
            messages=messages,
            **kwargs
        )
        
        # Track the call
        if hasattr(response, 'usage'):
            self.optimizer.track_call(
                prompt=prompt,
                model=model,
                input_tokens=response.usage.prompt_tokens,
                output_tokens=response.usage.completion_tokens
            )
        
        return response
    
    def _format_cached_response(self, cached_text: str):
        """Format cached response to match OpenAI response structure."""
        # Simplified cached response
        return type('obj', (object,), {
            'choices': [type('obj', (object,), {
                'message': type('obj', (object,), {
                    'content': cached_text
                })()
            })()],
            'cached': True
        })()


# Anthropic Integration
class AnthropicOptimizer:
    """Wrapper for Anthropic API with automatic cost optimization."""
    
    def __init__(self, anthropic_client, optimizer: CostOptimizerClient):
        """
        Initialize with Anthropic client and optimizer.
        
        Args:
            anthropic_client: Anthropic client instance
            optimizer: CostOptimizerClient instance
        """
        self.client = anthropic_client
        self.optimizer = optimizer
    
    def message(self, model: str, messages: list, **kwargs):
        """
        Create message with automatic tracking.
        
        Args:
            model: Model to use
            messages: Messages list
            **kwargs: Additional arguments for Anthropic API
            
        Returns:
            Anthropic response
        """
        # Extract prompt
        prompt = ' '.join([m.get('content', '') for m in messages])
        
        # Check cache
        cached = self.optimizer.get_cached_response(prompt, model)
        if cached:
            print("✅ Cache hit! Returning cached response.")
            return self._format_cached_response(cached)
        
        # Make API call
        response = self.client.messages.create(
            model=model,
            messages=messages,
            **kwargs
        )
        
        # Track the call
        if hasattr(response, 'usage'):
            self.optimizer.track_call(
                prompt=prompt,
                model=model,
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens
            )
        
        return response
    
    def _format_cached_response(self, cached_text: str):
        """Format cached response to match Anthropic response structure."""
        return type('obj', (object,), {
            'content': [type('obj', (object,), {
                'text': cached_text
            })()],
            'cached': True
        })()


# Example usage and testing
if __name__ == "__main__":
    # Initialize optimizer client
    optimizer = CostOptimizerClient(
        api_url="http://localhost:5000",
        enable_cache=True,
        auto_optimize=True
    )
    
    print("AI Cost Optimizer SDK Example\n")
    
    # Example 1: Manual tracking
    print("Example 1: Manual Tracking")
    print("-" * 50)
    result = optimizer.track_call(
        prompt="Write a short poem about Python programming",
        model="gpt-4-turbo",
        input_tokens=50,
        output_tokens=150
    )
    
    print(f"Cost: ${result.get('cost', 0):.4f}")
    print(f"Cache Hit: {result.get('cache_hit', False)}")
    if result.get('alternatives'):
        print(f"Best Alternative: {result['alternatives'][0]['model']}")
    
    print("\n")
    
    # Example 2: Simulate multiple calls
    print("Example 2: Simulating Multiple API Calls")
    print("-" * 50)
    
    test_calls = [
        ("Explain quantum computing", "claude-opus-4", 100, 300),
        ("Write a haiku", "gpt-3.5-turbo", 20, 30),
        ("Debug this code", "claude-sonnet-4", 500, 200),
    ]
    
    total_cost = 0
    for prompt, model, in_tokens, out_tokens in test_calls:
        result = optimizer.track_call(prompt, model, in_tokens, out_tokens)
        total_cost += result.get('cost', 0)
        print(f"✓ {prompt[:30]}... → ${result.get('cost', 0):.4f}")
    
    print(f"\nTotal Cost: ${total_cost:.4f}")
    
    # Example 3: Using decorator
    print("\n\nExample 3: Using Decorator")
    print("-" * 50)
    
    @track_ai_call(model="gpt-4", optimizer=optimizer)
    def generate_response(prompt):
        """Simulated AI function."""
        # Simulate response object with usage
        class Response:
            class Usage:
                prompt_tokens = 50
                completion_tokens = 100
            usage = Usage()
        return Response()
    
    response = generate_response("What is the meaning of life?")
    print("✓ Decorated function tracked automatically")
    
    print("\n" + "=" * 50)
    print("SDK Integration Complete!")
    print("Visit http://localhost:5000 to see the dashboard")
