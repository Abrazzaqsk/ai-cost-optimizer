#!/usr/bin/env python3
"""
Real-World Example: AI-Powered Customer Support System
This example shows how to integrate the Cost Optimizer into a production application.
"""

from typing import List, Dict
from ai_cost_optimizer import AIAPIOptimizer
from openai import OpenAI
import json

# ============================================================================
# Configuration
# ============================================================================

class Config:
    """Application configuration."""
    OPENAI_API_KEY = "your-openai-api-key-here"
    DEFAULT_MODEL = "gpt-4-turbo"
    FALLBACK_MODEL = "gpt-3.5-turbo"  # Cheaper fallback
    COST_THRESHOLD_PER_REQUEST = 0.05  # $0.05 per request
    

# ============================================================================
# Initialize Services
# ============================================================================

# Initialize OpenAI client
openai_client = OpenAI(api_key=Config.OPENAI_API_KEY)

# Initialize cost optimizer (singleton pattern)
cost_optimizer = AIAPIOptimizer()


# ============================================================================
# Core Application Logic
# ============================================================================

class CustomerSupportAgent:
    """AI-powered customer support agent with cost optimization."""
    
    def __init__(self):
        self.optimizer = cost_optimizer
        self.client = openai_client
        self.conversation_history = []
    
    def get_response(self, user_message: str, use_expensive_model: bool = False) -> Dict:
        """
        Get AI response with automatic cost optimization.
        
        Args:
            user_message: The customer's message
            use_expensive_model: Force use of premium model
            
        Returns:
            Dictionary with response and cost info
        """
        
        # Determine which model to use
        model = Config.DEFAULT_MODEL if use_expensive_model else self._select_optimal_model(user_message)
        
        # Build conversation context
        messages = self._build_messages(user_message)
        
        # Make the API call
        response = self.client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=500
        )
        
        # Track with optimizer
        tracking_result = self.optimizer.process_request(
            prompt=user_message,
            model=model,
            input_tokens=response.usage.prompt_tokens,
            output_tokens=response.usage.completion_tokens
        )
        
        # Check if we should suggest a cheaper model
        if tracking_result['cost'] > Config.COST_THRESHOLD_PER_REQUEST:
            self._log_expensive_request(tracking_result)
        
        # Store in conversation history
        self.conversation_history.append({
            'role': 'user',
            'content': user_message
        })
        self.conversation_history.append({
            'role': 'assistant',
            'content': response.choices[0].message.content
        })
        
        return {
            'response': response.choices[0].message.content,
            'model_used': model,
            'cost': tracking_result['cost'],
            'cache_hit': tracking_result['cache_hit'],
            'suggestions': tracking_result['alternatives'][:2] if tracking_result['alternatives'] else []
        }
    
    def _select_optimal_model(self, message: str) -> str:
        """
        Select the optimal model based on message complexity.
        Simple queries use cheaper models.
        """
        
        # Simple heuristics for model selection
        message_lower = message.lower()
        
        # Use cheaper model for simple queries
        simple_keywords = ['hello', 'hi', 'thanks', 'thank you', 'yes', 'no', 'ok']
        if any(keyword in message_lower for keyword in simple_keywords):
            return Config.FALLBACK_MODEL
        
        # Use cheaper model for short messages
        if len(message.split()) < 10:
            return Config.FALLBACK_MODEL
        
        # Use premium model for complex queries
        return Config.DEFAULT_MODEL
    
    def _build_messages(self, user_message: str) -> List[Dict]:
        """Build message list with conversation history."""
        
        system_message = {
            'role': 'system',
            'content': 'You are a helpful customer support agent. Be concise and friendly.'
        }
        
        # Include last 5 messages for context (to save tokens)
        recent_history = self.conversation_history[-5:] if len(self.conversation_history) > 5 else self.conversation_history
        
        messages = [system_message] + recent_history + [
            {'role': 'user', 'content': user_message}
        ]
        
        return messages
    
    def _log_expensive_request(self, tracking_result: Dict):
        """Log expensive requests for review."""
        print(f"⚠️  Expensive request detected: ${tracking_result['cost']:.4f}")
        
        if tracking_result['alternatives']:
            best_alt = tracking_result['alternatives'][0]
            print(f"💡 Could save {best_alt['cost_savings']:.0f}% with {best_alt['model']}")
    
    def get_conversation_cost(self) -> float:
        """Get total cost of current conversation."""
        costs = self.optimizer.tracker.get_costs('hour', 1)
        return costs['total_cost']
    
    def reset_conversation(self):
        """Reset conversation history."""
        self.conversation_history = []


# ============================================================================
# Batch Processing Example
# ============================================================================

class BatchEmailProcessor:
    """Process multiple emails efficiently with cost optimization."""
    
    def __init__(self):
        self.optimizer = cost_optimizer
        self.client = openai_client
    
    def classify_emails(self, emails: List[str]) -> List[Dict]:
        """
        Classify multiple emails with optimized costs.
        Uses cheaper model for simple classification.
        """
        
        results = []
        model = "gpt-3.5-turbo"  # Use cheap model for classification
        
        for email in emails:
            prompt = f"Classify this email as: 'urgent', 'normal', or 'spam'\n\nEmail: {email}\n\nClassification:"
            
            response = self.client.chat.completions.create(
                model=model,
                messages=[{'role': 'user', 'content': prompt}],
                max_tokens=10
            )
            
            # Track the call
            tracking = self.optimizer.process_request(
                prompt=prompt,
                model=model,
                input_tokens=response.usage.prompt_tokens,
                output_tokens=response.usage.completion_tokens
            )
            
            results.append({
                'email': email[:50] + '...',
                'classification': response.choices[0].message.content.strip(),
                'cost': tracking['cost']
            })
        
        total_cost = sum(r['cost'] for r in results)
        print(f"\n📊 Processed {len(emails)} emails for ${total_cost:.4f}")
        
        return results


# ============================================================================
# Cost Monitoring
# ============================================================================

class CostMonitor:
    """Monitor and report on AI costs."""
    
    def __init__(self):
        self.optimizer = cost_optimizer
    
    def get_daily_summary(self) -> str:
        """Get daily cost summary."""
        costs = self.optimizer.tracker.get_costs('day', 24)
        
        summary = f"""
📊 Daily AI Cost Summary
{'='*50}
Total Spend: ${costs['total_cost']:.2f}
Total Calls: {costs['total_calls']}
Average Cost/Call: ${costs['total_cost']/max(costs['total_calls'],1):.4f}
Cache Hit Rate: {costs['cache_hit_rate']:.1f}%

Top Models:
"""
        
        for model_data in costs['by_model'][:3]:
            summary += f"  • {model_data['model']}: ${model_data['cost']:.2f} ({model_data['calls']} calls)\n"
        
        return summary
    
    def check_budget_status(self, daily_budget: float = 100.0) -> Dict:
        """Check if we're within budget."""
        costs = self.optimizer.tracker.get_costs('day', 24)
        
        remaining = daily_budget - costs['total_cost']
        percentage_used = (costs['total_cost'] / daily_budget) * 100
        
        status = {
            'budget': daily_budget,
            'spent': costs['total_cost'],
            'remaining': remaining,
            'percentage_used': percentage_used,
            'status': 'ok' if remaining > 0 else 'over_budget'
        }
        
        if status['status'] == 'over_budget':
            print(f"🚨 ALERT: Over budget by ${abs(remaining):.2f}!")
        elif percentage_used > 80:
            print(f"⚠️  WARNING: {percentage_used:.1f}% of daily budget used")
        
        return status


# ============================================================================
# Main Application
# ============================================================================

def main():
    """Main application demonstration."""
    
    print("=" * 70)
    print("  AI-Powered Customer Support System")
    print("  with Cost Optimization")
    print("=" * 70)
    
    # Initialize components
    agent = CustomerSupportAgent()
    batch_processor = BatchEmailProcessor()
    monitor = CostMonitor()
    
    # Example 1: Customer Support Conversation
    print("\n1. Customer Support Example")
    print("-" * 70)
    
    support_queries = [
        "Hi, I need help with my order",
        "My order number is #12345. It hasn't arrived yet.",
        "It's been 2 weeks. Can you check the status?",
    ]
    
    for query in support_queries:
        print(f"\nCustomer: {query}")
        result = agent.get_response(query)
        print(f"Agent: {result['response']}")
        print(f"💰 Cost: ${result['cost']:.4f} | Model: {result['model_used']} | Cache: {result['cache_hit']}")
        
        if result['suggestions']:
            print(f"💡 Suggestion: {result['suggestions'][0]['model']} could save {result['suggestions'][0]['cost_savings']:.0f}%")
    
    print(f"\nTotal conversation cost: ${agent.get_conversation_cost():.4f}")
    
    # Example 2: Batch Email Processing
    print("\n\n2. Batch Email Classification")
    print("-" * 70)
    
    emails = [
        "URGENT: Your account will be suspended!",
        "Meeting reminder for tomorrow at 2pm",
        "Congratulations! You've won $1,000,000!!!",
        "Please review the attached document",
        "RE: Project update - Q4 2024",
    ]
    
    classifications = batch_processor.classify_emails(emails)
    
    for result in classifications:
        print(f"  {result['email']:<50} → {result['classification']:<10} (${result['cost']:.4f})")
    
    # Example 3: Cost Monitoring
    print("\n\n3. Cost Monitoring & Budget")
    print("-" * 70)
    
    print(monitor.get_daily_summary())
    
    budget_status = monitor.check_budget_status(daily_budget=1.00)
    print(f"\nBudget Status: {budget_status['percentage_used']:.1f}% used")
    print(f"Remaining: ${budget_status['remaining']:.2f}")
    
    # Example 4: Optimization Report
    print("\n\n4. Optimization Recommendations")
    print("-" * 70)
    
    report = cost_optimizer.get_optimization_report()
    print(report)
    
    print("\n" + "=" * 70)
    print("  Demo Complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
