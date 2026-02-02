#!/usr/bin/env python3
"""
AI API Cost Optimizer - Complete Example
Demonstrates all features: tracking, caching, optimization, and reporting.
"""

from ai_cost_optimizer import AIAPIOptimizer, ModelOptimizer
import time
import random

def print_section(title):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")

def simulate_api_calls():
    """Simulate various AI API calls to demonstrate the optimizer."""
    
    print_section("🚀 AI API Cost Optimizer - Complete Demo")
    
    # Initialize the optimizer
    optimizer = AIAPIOptimizer()
    print("✓ Optimizer initialized")
    
    # Simulate various types of AI tasks
    scenarios = [
        # (prompt, model, input_tokens, output_tokens, description)
        ("Write a poem about programming", "gpt-4-turbo", 50, 200, "Creative writing"),
        ("Summarize this 10-page document", "claude-sonnet-4", 2500, 300, "Document summarization"),
        ("Translate 'Hello' to Spanish", "gpt-3.5-turbo", 20, 10, "Simple translation"),
        ("Debug this complex algorithm", "claude-opus-4", 800, 400, "Code debugging"),
        ("Classify customer sentiment", "claude-haiku-4", 150, 30, "Classification task"),
        ("Write a poem about programming", "gpt-4-turbo", 50, 200, "Duplicate request (cache test)"),
        ("Generate product descriptions", "gemini-pro", 100, 250, "Batch content generation"),
        ("Analyze financial data", "gpt-4", 600, 350, "Data analysis"),
        ("Create unit tests for code", "claude-sonnet-4", 400, 300, "Code generation"),
        ("Explain quantum physics simply", "gpt-4-turbo", 80, 400, "Educational content"),
    ]
    
    print_section("📊 Simulating 10 API Calls")
    
    total_cost = 0
    total_saved = 0
    cache_hits = 0
    
    for i, (prompt, model, in_tokens, out_tokens, description) in enumerate(scenarios, 1):
        print(f"\n[{i}/10] {description}")
        print(f"  Prompt: {prompt[:50]}...")
        print(f"  Model: {model}")
        
        # Process the request
        result = optimizer.process_request(
            prompt=prompt,
            model=model,
            input_tokens=in_tokens,
            output_tokens=out_tokens
        )
        
        # Display results
        cost = result['cost']
        total_cost += cost
        
        if result['cache_hit']:
            cache_hits += 1
            total_saved += cost
            print(f"  ✅ CACHE HIT! Saved ${cost:.4f}")
        else:
            print(f"  💰 Cost: ${cost:.4f}")
        
        print(f"  📋 Task Type: {result['task_type']}")
        
        # Show alternatives
        if result['alternatives']:
            best_alt = result['alternatives'][0]
            print(f"  💡 Suggestion: Use {best_alt['model']} for {best_alt['cost_savings']:.0f}% savings")
        
        # Add small delay for realism
        time.sleep(0.3)
    
    print_section("📈 Session Summary")
    
    print(f"Total API Calls: {len(scenarios)}")
    print(f"Cache Hits: {cache_hits} ({cache_hits/len(scenarios)*100:.1f}%)")
    print(f"Total Cost: ${total_cost:.4f}")
    print(f"Total Saved: ${total_saved:.4f}")
    print(f"Effective Cost: ${total_cost - total_saved:.4f}")
    
    # Get comprehensive dashboard data
    print_section("🎯 Cost Analysis")
    
    costs_24h = optimizer.tracker.get_costs('day', 24)
    
    print(f"Total Calls: {costs_24h['total_calls']}")
    print(f"Input Tokens: {costs_24h['input_tokens']:,}")
    print(f"Output Tokens: {costs_24h['output_tokens']:,}")
    print(f"Average Cost per Call: ${costs_24h['total_cost'] / max(costs_24h['total_calls'], 1):.4f}")
    
    # Model breakdown
    if costs_24h['by_model']:
        print("\n📊 Cost by Model:")
        for item in costs_24h['by_model'][:5]:
            percentage = (item['cost'] / costs_24h['total_cost'] * 100) if costs_24h['total_cost'] > 0 else 0
            print(f"  • {item['model']:<20} ${item['cost']:>7.4f} ({percentage:>5.1f}%)")
    
    # Task breakdown
    if costs_24h['by_task']:
        print("\n🎯 Cost by Task Type:")
        for item in costs_24h['by_task']:
            percentage = (item['cost'] / costs_24h['total_cost'] * 100) if costs_24h['total_cost'] > 0 else 0
            print(f"  • {item['task']:<20} ${item['cost']:>7.4f} ({percentage:>5.1f}%)")
    
    # Cache statistics
    print_section("⚡ Cache Performance")
    
    cache_stats = optimizer.cache.get_stats()
    print(f"Total Cache Entries: {cache_stats['total_entries']}")
    print(f"Total Cache Hits: {cache_stats['total_hits']}")
    print(f"Total Savings: ${cache_stats['total_cost_saved']:.4f}")
    print(f"Hit Rate: {costs_24h['cache_hit_rate']:.1f}%")
    
    if cache_stats['by_model']:
        print("\n💾 Cache Stats by Model:")
        for item in cache_stats['by_model']:
            print(f"  • {item['model']:<20} {item['entries']:>3} entries, {item['hits']:>3} hits, ${item['saved']:>7.4f} saved")
    
    # Optimization suggestions
    print_section("💡 Optimization Recommendations")
    
    # Find the most expensive model
    if costs_24h['by_model']:
        most_expensive = costs_24h['by_model'][0]
        print(f"Your most expensive model: {most_expensive['model']} (${most_expensive['cost']:.4f})")
        print(f"\nAlternative suggestions for similar tasks:")
        
        alternatives = ModelOptimizer.suggest_alternatives(
            most_expensive['model'],
            'general',
            max_cost_increase=0.0
        )
        
        for i, alt in enumerate(alternatives[:3], 1):
            print(f"\n{i}. {alt['model']} ({alt['provider']})")
            print(f"   Cost Savings: {alt['cost_savings']:.1f}%")
            print(f"   Quality Tier: {alt['quality_tier']}")
            print(f"   Recommendation: {alt['recommendation']}")
    
    # Show potential savings
    if costs_24h['total_cost'] > 0:
        print("\n📊 Potential Savings Analysis:")
        
        # Conservative estimate: 30% from better model selection
        model_savings = costs_24h['total_cost'] * 0.30
        
        # Cache improvement: if hit rate is low, show potential
        cache_potential = 0
        if costs_24h['cache_hit_rate'] < 50:
            cache_potential = costs_24h['total_cost'] * (50 - costs_24h['cache_hit_rate']) / 100
        
        total_potential = model_savings + cache_potential
        
        print(f"  • Better model selection: ${model_savings:.4f} (30% of current spend)")
        if cache_potential > 0:
            print(f"  • Improved caching: ${cache_potential:.4f} (reaching 50% hit rate)")
        print(f"  • TOTAL POTENTIAL: ${total_potential:.4f} ({total_potential/costs_24h['total_cost']*100:.1f}% reduction)")
    
    # Show full optimization report
    print_section("📋 Full Optimization Report")
    print(optimizer.get_optimization_report())
    
    # Demonstrate model comparison
    print_section("🔍 Model Comparison Example")
    
    print("Comparing models for 'code generation' task:\n")
    
    test_model = "gpt-4-turbo"
    alternatives = ModelOptimizer.suggest_alternatives(test_model, 'coding')
    
    print(f"Current Model: {test_model}")
    print("\nAlternatives ranked by cost savings:\n")
    
    for i, alt in enumerate(alternatives[:5], 1):
        quality_indicator = "⭐" * (6 - alt['quality_tier'])
        print(f"{i}. {alt['model']:<25} {quality_indicator}")
        print(f"   Provider: {alt['provider']:<15} Savings: {alt['cost_savings']:>5.1f}%")
        print(f"   {alt['recommendation']}")
        print()
    
    # Final tips
    print_section("✨ Quick Tips for Maximum Savings")
    
    tips = [
        "1. Use caching for repeated queries - can save 40-60% on costs",
        "2. Route simple tasks to cheaper models (GPT-3.5, Claude Haiku)",
        "3. Reserve premium models (GPT-4, Claude Opus) for complex reasoning",
        "4. Monitor your hourly costs to catch spikes early",
        "5. Set up alert thresholds to prevent budget overruns",
        "6. Batch similar requests to improve cache hit rates",
        "7. Regularly review the optimization report for opportunities",
        "8. Use task-specific models (e.g., Gemini Pro for translations)",
    ]
    
    for tip in tips:
        print(f"  {tip}")
    
    print("\n" + "=" * 70)
    print("  🎉 Demo Complete! Visit http://localhost:5000 for the dashboard")
    print("=" * 70 + "\n")


def demo_real_time_monitoring():
    """Demonstrate real-time cost monitoring with alerts."""
    
    print_section("🚨 Real-Time Alert System Demo")
    
    optimizer = AIAPIOptimizer()
    
    # Set low thresholds for demo purposes
    optimizer.tracker.alert_thresholds = {
        'hourly': 0.10,   # $0.10/hour for demo
        'daily': 1.00,    # $1.00/day for demo
        'monthly': 10.00  # $10.00/month for demo
    }
    
    print("Alert thresholds set:")
    print(f"  Hourly: ${optimizer.tracker.alert_thresholds['hourly']:.2f}")
    print(f"  Daily: ${optimizer.tracker.alert_thresholds['daily']:.2f}")
    print(f"  Monthly: ${optimizer.tracker.alert_thresholds['monthly']:.2f}")
    
    print("\nSimulating high-cost API calls to trigger alerts...\n")
    
    # Simulate expensive calls
    for i in range(5):
        optimizer.process_request(
            prompt=f"Complex analysis task {i+1}",
            model="gpt-4",
            input_tokens=1000,
            output_tokens=500
        )
        time.sleep(0.2)
    
    # Check for alerts
    alerts = optimizer.tracker.get_recent_alerts(24)
    
    if alerts:
        print(f"\n⚠️  {len(alerts)} Alert(s) Triggered:\n")
        for alert in alerts:
            icon = "🚨" if alert.severity == 'critical' else "⚠️"
            print(f"{icon} [{alert.severity.upper()}] {alert.message}")
            print(f"   Current: ${alert.current_cost:.2f} | Threshold: ${alert.threshold:.2f}")
            print()
    else:
        print("✅ No alerts - costs within thresholds")


if __name__ == "__main__":
    # Run the main demo
    simulate_api_calls()
    
    # Optional: uncomment to see alert system demo
    # demo_real_time_monitoring()
