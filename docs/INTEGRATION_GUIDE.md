# Integration Guide - AI API Cost Optimizer

This guide shows how to integrate the AI API Cost Optimizer into your existing codebase.

## Table of Contents
1. [Basic Integration](#basic-integration)
2. [OpenAI Integration](#openai-integration)
3. [Anthropic Integration](#anthropic-integration)
4. [FastAPI Integration](#fastapi-integration)
5. [Django Integration](#django-integration)
6. [Celery Task Integration](#celery-task-integration)
7. [Testing Integration](#testing-integration)

---

## Basic Integration

### Step 1: Install Dependencies

```bash
pip install flask flask-cors requests
```

### Step 2: Copy Files to Your Project

```
your_project/
├── ai_cost_optimizer/
│   ├── __init__.py          # Create this
│   ├── optimizer.py         # Rename ai_cost_optimizer.py
│   ├── sdk.py              # Copy as-is
│   └── config.py           # Copy as-is
├── your_app.py
└── requirements.txt
```

### Step 3: Create `__init__.py`

```python
# ai_cost_optimizer/__init__.py
from .optimizer import (
    AIAPIOptimizer,
    CacheManager,
    CostTracker,
    ModelOptimizer,
    MODEL_CONFIGS
)
from .sdk import (
    CostOptimizerClient,
    OpenAIOptimizer,
    AnthropicOptimizer,
    track_ai_call
)

__all__ = [
    'AIAPIOptimizer',
    'CacheManager',
    'CostTracker',
    'ModelOptimizer',
    'MODEL_CONFIGS',
    'CostOptimizerClient',
    'OpenAIOptimizer',
    'AnthropicOptimizer',
    'track_ai_call'
]
```

### Step 4: Basic Usage in Your Code

```python
# your_app.py
from ai_cost_optimizer import AIAPIOptimizer

# Initialize once (singleton pattern recommended)
optimizer = AIAPIOptimizer()

def process_user_query(user_prompt):
    """Process user query with cost tracking."""
    
    # Your AI API call here
    response = your_ai_call(user_prompt)
    
    # Track the call
    optimizer.process_request(
        prompt=user_prompt,
        model="gpt-4-turbo",
        input_tokens=response.usage.prompt_tokens,
        output_tokens=response.usage.completion_tokens
    )
    
    return response
```

---

## OpenAI Integration

### Method 1: Direct Tracking

```python
# openai_integration.py
from openai import OpenAI
from ai_cost_optimizer import AIAPIOptimizer

client = OpenAI(api_key="your-api-key")
optimizer = AIAPIOptimizer()

def chat_with_tracking(messages, model="gpt-4-turbo"):
    """OpenAI chat with automatic cost tracking."""
    
    response = client.chat.completions.create(
        model=model,
        messages=messages
    )
    
    # Track the call
    result = optimizer.process_request(
        prompt=str(messages),
        model=model,
        input_tokens=response.usage.prompt_tokens,
        output_tokens=response.usage.completion_tokens
    )
    
    # Print optimization suggestions
    if result['alternatives']:
        best_alt = result['alternatives'][0]
        print(f"💡 Consider {best_alt['model']} for {best_alt['cost_savings']:.0f}% savings")
    
    return response

# Usage
messages = [{"role": "user", "content": "Hello!"}]
response = chat_with_tracking(messages)
```

### Method 2: Using the Wrapper Class

```python
# openai_wrapper_integration.py
from openai import OpenAI
from ai_cost_optimizer import OpenAIOptimizer, CostOptimizerClient

# Initialize
openai_client = OpenAI(api_key="your-api-key")
cost_client = CostOptimizerClient(api_url="http://localhost:5000")
optimized_client = OpenAIOptimizer(openai_client, cost_client)

# Use exactly like OpenAI client - tracking happens automatically!
response = optimized_client.chat_completion(
    model="gpt-4-turbo",
    messages=[{"role": "user", "content": "Explain quantum computing"}]
)

print(response.choices[0].message.content)
```

### Method 3: Using Decorator

```python
# openai_decorator_integration.py
from openai import OpenAI
from ai_cost_optimizer import track_ai_call, CostOptimizerClient

client = OpenAI(api_key="your-api-key")
optimizer = CostOptimizerClient()

@track_ai_call(model="gpt-4-turbo", optimizer=optimizer)
def generate_content(prompt):
    """Generate content with automatic tracking."""
    response = client.chat.completions.create(
        model="gpt-4-turbo",
        messages=[{"role": "user", "content": prompt}]
    )
    return response

# Automatically tracked!
result = generate_content("Write a poem about AI")
```

---

## Anthropic Integration

### Method 1: Direct Integration

```python
# anthropic_integration.py
from anthropic import Anthropic
from ai_cost_optimizer import AIAPIOptimizer

client = Anthropic(api_key="your-api-key")
optimizer = AIAPIOptimizer()

def claude_with_tracking(prompt, model="claude-sonnet-4-20250514"):
    """Anthropic Claude with cost tracking."""
    
    response = client.messages.create(
        model=model,
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    )
    
    # Track the call
    optimizer.process_request(
        prompt=prompt,
        model=model,
        input_tokens=response.usage.input_tokens,
        output_tokens=response.usage.output_tokens
    )
    
    return response

# Usage
response = claude_with_tracking("Explain machine learning")
print(response.content[0].text)
```

### Method 2: Using Wrapper

```python
# anthropic_wrapper_integration.py
from anthropic import Anthropic
from ai_cost_optimizer import AnthropicOptimizer, CostOptimizerClient

# Initialize
anthropic_client = Anthropic(api_key="your-api-key")
cost_client = CostOptimizerClient()
optimized_client = AnthropicOptimizer(anthropic_client, cost_client)

# Use with automatic tracking
response = optimized_client.message(
    model="claude-sonnet-4",
    messages=[{"role": "user", "content": "Hello Claude!"}]
)

print(response.content[0].text)
```

---

## FastAPI Integration

```python
# fastapi_integration.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from ai_cost_optimizer import AIAPIOptimizer, CostOptimizerClient
from openai import OpenAI
import uvicorn

app = FastAPI()

# Initialize optimizer
optimizer = AIAPIOptimizer()
openai_client = OpenAI(api_key="your-api-key")

class ChatRequest(BaseModel):
    message: str
    model: str = "gpt-4-turbo"

class ChatResponse(BaseModel):
    response: str
    cost: float
    cache_hit: bool
    alternatives: list

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Chat endpoint with automatic cost tracking."""
    
    # Call OpenAI
    response = openai_client.chat.completions.create(
        model=request.model,
        messages=[{"role": "user", "content": request.message}]
    )
    
    # Track with optimizer
    tracking_result = optimizer.process_request(
        prompt=request.message,
        model=request.model,
        input_tokens=response.usage.prompt_tokens,
        output_tokens=response.usage.completion_tokens
    )
    
    return ChatResponse(
        response=response.choices[0].message.content,
        cost=tracking_result['cost'],
        cache_hit=tracking_result['cache_hit'],
        alternatives=tracking_result['alternatives'][:3]
    )

@app.get("/costs/dashboard")
async def get_costs():
    """Get cost dashboard data."""
    return optimizer.get_dashboard_data()

@app.get("/costs/report")
async def get_report():
    """Get optimization report."""
    return {"report": optimizer.get_optimization_report()}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

Usage:
```bash
# Start the FastAPI server
python fastapi_integration.py

# Make requests
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello AI!", "model": "gpt-4-turbo"}'

# Get cost dashboard
curl http://localhost:8000/costs/dashboard
```

---

## Django Integration

### Step 1: Add to Django Settings

```python
# settings.py
from ai_cost_optimizer import AIAPIOptimizer

# Initialize optimizer (singleton)
AI_OPTIMIZER = AIAPIOptimizer()
```

### Step 2: Create Django View

```python
# views.py
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from openai import OpenAI
import json

openai_client = OpenAI(api_key="your-api-key")

@csrf_exempt
def chat_view(request):
    """Django chat view with cost tracking."""
    
    if request.method == 'POST':
        data = json.loads(request.body)
        prompt = data.get('prompt')
        model = data.get('model', 'gpt-4-turbo')
        
        # Call OpenAI
        response = openai_client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}]
        )
        
        # Track with optimizer
        tracking = settings.AI_OPTIMIZER.process_request(
            prompt=prompt,
            model=model,
            input_tokens=response.usage.prompt_tokens,
            output_tokens=response.usage.completion_tokens
        )
        
        return JsonResponse({
            'response': response.choices[0].message.content,
            'cost': tracking['cost'],
            'cache_hit': tracking['cache_hit'],
            'suggestions': tracking['alternatives'][:3]
        })
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

def cost_dashboard(request):
    """Cost dashboard view."""
    dashboard_data = settings.AI_OPTIMIZER.get_dashboard_data()
    return JsonResponse(dashboard_data)
```

### Step 3: Add URLs

```python
# urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('api/chat/', views.chat_view, name='chat'),
    path('api/costs/', views.cost_dashboard, name='costs'),
]
```

---

## Celery Task Integration

```python
# celery_tasks.py
from celery import Celery
from ai_cost_optimizer import AIAPIOptimizer
from openai import OpenAI

app = Celery('tasks', broker='redis://localhost:6379')

# Initialize optimizer
optimizer = AIAPIOptimizer()
openai_client = OpenAI(api_key="your-api-key")

@app.task
def process_ai_task(prompt, model='gpt-4-turbo'):
    """Celery task with AI cost tracking."""
    
    # Call AI
    response = openai_client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}]
    )
    
    # Track cost
    tracking = optimizer.process_request(
        prompt=prompt,
        model=model,
        input_tokens=response.usage.prompt_tokens,
        output_tokens=response.usage.completion_tokens
    )
    
    return {
        'response': response.choices[0].message.content,
        'cost': tracking['cost'],
        'cache_hit': tracking['cache_hit']
    }

@app.task
def generate_cost_report():
    """Periodic task to generate cost reports."""
    report = optimizer.get_optimization_report()
    
    # Send to email, Slack, etc.
    send_report_notification(report)
    
    return report

# Schedule periodic reports
app.conf.beat_schedule = {
    'daily-cost-report': {
        'task': 'celery_tasks.generate_cost_report',
        'schedule': 86400.0,  # Daily
    },
}
```

---

## Testing Integration

```python
# test_integration.py
import pytest
from ai_cost_optimizer import AIAPIOptimizer, ModelOptimizer

@pytest.fixture
def optimizer():
    """Create optimizer instance for testing."""
    return AIAPIOptimizer()

def test_cost_tracking(optimizer):
    """Test that cost tracking works correctly."""
    
    result = optimizer.process_request(
        prompt="Test prompt",
        model="gpt-4-turbo",
        input_tokens=50,
        output_tokens=100
    )
    
    assert result['cost'] > 0
    assert 'alternatives' in result
    assert result['task_type'] is not None

def test_cache_functionality(optimizer):
    """Test cache hit on duplicate request."""
    
    prompt = "Test caching with this unique prompt"
    model = "gpt-4-turbo"
    
    # First call
    result1 = optimizer.process_request(prompt, model, 50, 100)
    assert result1['cache_hit'] == False
    
    # Second call (should hit cache)
    result2 = optimizer.process_request(prompt, model, 50, 100)
    assert result2['cache_hit'] == True
    assert result2['cost_saved'] > 0

def test_model_suggestions(optimizer):
    """Test model suggestion engine."""
    
    alternatives = ModelOptimizer.suggest_alternatives(
        "gpt-4-turbo",
        "summarization"
    )
    
    assert len(alternatives) > 0
    assert all('cost_savings' in alt for alt in alternatives)
    assert all('recommendation' in alt for alt in alternatives)

def test_cost_alerts(optimizer):
    """Test cost alert system."""
    
    # Set low threshold
    optimizer.tracker.alert_thresholds['hourly'] = 0.01
    
    # Make expensive call
    optimizer.process_request("Test", "gpt-4", 1000, 1000)
    
    # Check for alerts
    alerts = optimizer.tracker.get_recent_alerts(24)
    assert len(alerts) > 0
```

---

## Environment-Specific Configuration

### Development
```python
# config/development.py
from ai_cost_optimizer import AIAPIOptimizer

# Use local databases for development
optimizer = AIAPIOptimizer()
optimizer.tracker.db_path = "dev_costs.db"
optimizer.cache.db_path = "dev_cache.db"

# Lower thresholds for testing
optimizer.tracker.alert_thresholds = {
    'hourly': 1.0,
    'daily': 10.0,
    'monthly': 100.0
}
```

### Production
```python
# config/production.py
from ai_cost_optimizer import AIAPIOptimizer
import os

optimizer = AIAPIOptimizer()

# Production databases
optimizer.tracker.db_path = os.getenv('COST_DB_PATH', '/data/costs.db')
optimizer.cache.db_path = os.getenv('CACHE_DB_PATH', '/data/cache.db')

# Production thresholds
optimizer.tracker.alert_thresholds = {
    'hourly': 50.0,
    'daily': 500.0,
    'monthly': 10000.0
}
```

---

## Docker Integration

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ai_cost_optimizer/ ./ai_cost_optimizer/
COPY your_app.py .

# Create volume for databases
VOLUME ["/data"]

ENV COST_DB_PATH=/data/costs.db
ENV CACHE_DB_PATH=/data/cache.db

CMD ["python", "your_app.py"]
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - ./data:/data
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - COST_DB_PATH=/data/costs.db
      - CACHE_DB_PATH=/data/cache.db
  
  dashboard:
    build: .
    command: python app.py
    ports:
      - "5000:5000"
    volumes:
      - ./data:/data
```

---

## Best Practices

1. **Singleton Pattern**: Initialize optimizer once and reuse
```python
# utils/optimizer.py
from ai_cost_optimizer import AIAPIOptimizer

_optimizer_instance = None

def get_optimizer():
    global _optimizer_instance
    if _optimizer_instance is None:
        _optimizer_instance = AIAPIOptimizer()
    return _optimizer_instance
```

2. **Async Support**: For async applications
```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

executor = ThreadPoolExecutor()

async def track_async(prompt, model, in_tokens, out_tokens):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(
        executor,
        optimizer.process_request,
        prompt, model, in_tokens, out_tokens
    )
```

3. **Error Handling**
```python
def safe_track(prompt, model, in_tokens, out_tokens):
    try:
        return optimizer.process_request(prompt, model, in_tokens, out_tokens)
    except Exception as e:
        logger.error(f"Cost tracking failed: {e}")
        # Continue execution even if tracking fails
        return {'cost': 0, 'cache_hit': False, 'alternatives': []}
```

---

## Monitoring & Alerting

```python
# monitoring.py
from ai_cost_optimizer import AIAPIOptimizer
import requests

optimizer = AIAPIOptimizer()

def check_costs_and_alert():
    """Check costs and send alerts if needed."""
    
    alerts = optimizer.tracker.get_recent_alerts(1)
    
    for alert in alerts:
        if alert.severity == 'critical':
            # Send to Slack, email, etc.
            send_slack_alert(f"🚨 {alert.message}")
    
    # Get daily report
    costs = optimizer.tracker.get_costs('day', 24)
    
    if costs['total_cost'] > 100:  # $100/day threshold
        send_email_report(optimizer.get_optimization_report())

def send_slack_alert(message):
    webhook_url = "your-slack-webhook"
    requests.post(webhook_url, json={"text": message})
```

This integration guide covers the most common scenarios. Adapt as needed for your specific use case!
