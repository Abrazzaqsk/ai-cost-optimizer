#!/usr/bin/env python3
"""
AI API Cost Optimizer
Monitors AI API usage in real-time, detects cost spikes, suggests cheaper alternatives,
and implements intelligent caching strategies.
"""

import sqlite3
import json
import hashlib
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import threading
from collections import defaultdict


class AIProvider(Enum):
    """Supported AI providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    COHERE = "cohere"
    MISTRAL = "mistral"


@dataclass
class ModelConfig:
    """Configuration for AI models with pricing."""
    provider: AIProvider
    model_name: str
    input_cost_per_1k: float  # USD per 1K tokens
    output_cost_per_1k: float  # USD per 1K tokens
    context_window: int
    quality_tier: int  # 1=best, 5=basic


# Model pricing database (as of late 2024/early 2025)
MODEL_CONFIGS = {
    # OpenAI
    "gpt-4-turbo": ModelConfig(AIProvider.OPENAI, "gpt-4-turbo", 0.01, 0.03, 128000, 1),
    "gpt-4": ModelConfig(AIProvider.OPENAI, "gpt-4", 0.03, 0.06, 8192, 1),
    "gpt-3.5-turbo": ModelConfig(AIProvider.OPENAI, "gpt-3.5-turbo", 0.0005, 0.0015, 16385, 3),
    
    # Anthropic
    "claude-opus-4": ModelConfig(AIProvider.ANTHROPIC, "claude-opus-4", 0.015, 0.075, 200000, 1),
    "claude-sonnet-4": ModelConfig(AIProvider.ANTHROPIC, "claude-sonnet-4", 0.003, 0.015, 200000, 2),
    "claude-haiku-4": ModelConfig(AIProvider.ANTHROPIC, "claude-haiku-4", 0.0008, 0.004, 200000, 3),
    
    # Google
    "gemini-pro": ModelConfig(AIProvider.GOOGLE, "gemini-pro", 0.00025, 0.0005, 32000, 2),
    "gemini-ultra": ModelConfig(AIProvider.GOOGLE, "gemini-ultra", 0.002, 0.006, 32000, 1),
    
    # Cohere
    "command": ModelConfig(AIProvider.COHERE, "command", 0.001, 0.002, 4096, 3),
    
    # Mistral
    "mistral-large": ModelConfig(AIProvider.MISTRAL, "mistral-large", 0.004, 0.012, 32000, 2),
    "mistral-medium": ModelConfig(AIProvider.MISTRAL, "mistral-medium", 0.0027, 0.0081, 32000, 2),
}


@dataclass
class APICall:
    """Represents a single API call."""
    id: Optional[int]
    timestamp: datetime
    provider: AIProvider
    model: str
    prompt: str
    response: str
    input_tokens: int
    output_tokens: int
    cost: float
    cache_hit: bool
    task_type: Optional[str]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['provider'] = self.provider.value
        return data


@dataclass
class CostAlert:
    """Represents a cost spike alert."""
    timestamp: datetime
    alert_type: str
    message: str
    current_cost: float
    threshold: float
    severity: str  # 'warning', 'critical'


class CacheManager:
    """Manages intelligent caching of API responses."""
    
    def __init__(self, db_path: str = "ai_cache.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize cache database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cache (
                cache_key TEXT PRIMARY KEY,
                prompt_hash TEXT,
                model TEXT,
                response TEXT,
                tokens_saved INT,
                cost_saved REAL,
                hit_count INT DEFAULT 1,
                created_at TIMESTAMP,
                last_accessed TIMESTAMP,
                expires_at TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()
    
    def _generate_cache_key(self, prompt: str, model: str, task_type: str) -> str:
        """Generate cache key from prompt and model."""
        combined = f"{task_type}:{model}:{prompt}".encode('utf-8')
        return hashlib.sha256(combined).hexdigest()
    
    def get(self, prompt: str, model: str, task_type: str = "general") -> Optional[str]:
        """Retrieve cached response if available."""
        cache_key = self._generate_cache_key(prompt, model, task_type)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT response, hit_count FROM cache 
            WHERE cache_key = ? AND (expires_at IS NULL OR expires_at > ?)
        """, (cache_key, datetime.now().isoformat()))
        
        result = cursor.fetchone()
        
        if result:
            response, hit_count = result
            # Update hit count and last accessed
            cursor.execute("""
                UPDATE cache 
                SET hit_count = ?, last_accessed = ?
                WHERE cache_key = ?
            """, (hit_count + 1, datetime.now().isoformat(), cache_key))
            conn.commit()
        
        conn.close()
        return result[0] if result else None
    
    def set(self, prompt: str, model: str, response: str, tokens: int, 
            cost: float, task_type: str = "general", ttl_hours: int = 168):
        """Store response in cache."""
        cache_key = self._generate_cache_key(prompt, model, task_type)
        prompt_hash = hashlib.md5(prompt.encode()).hexdigest()
        now = datetime.now().isoformat()
        expires_at = (datetime.now() + timedelta(hours=ttl_hours)).isoformat() if ttl_hours else None
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO cache 
            (cache_key, prompt_hash, model, response, tokens_saved, cost_saved, 
             created_at, last_accessed, expires_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (cache_key, prompt_hash, model, response, tokens, cost,
              now, now, expires_at))
        conn.commit()
        conn.close()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*), SUM(hit_count), SUM(cost_saved) FROM cache")
        count, total_hits, total_saved = cursor.fetchone()
        
        cursor.execute("""
            SELECT model, COUNT(*), SUM(hit_count), SUM(cost_saved) 
            FROM cache GROUP BY model
        """)
        by_model = cursor.fetchall()
        
        conn.close()
        
        return {
            'total_entries': count or 0,
            'total_hits': (total_hits or 0) - (count or 0),  # Subtract initial hits
            'total_cost_saved': total_saved or 0,
            'by_model': [{'model': m, 'entries': c, 'hits': h, 'saved': s} 
                        for m, c, h, s in by_model]
        }
    
    def cleanup_expired(self):
        """Remove expired cache entries."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM cache WHERE expires_at < ?", (datetime.now().isoformat(),))
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        return deleted


class CostTracker:
    """Tracks API costs and usage patterns."""
    
    def __init__(self, db_path: str = "ai_costs.db"):
        self.db_path = db_path
        self._init_db()
        self.alert_thresholds = {
            'hourly': 10.0,    # $10/hour
            'daily': 100.0,    # $100/day
            'monthly': 2000.0  # $2000/month
        }
        self.alerts: List[CostAlert] = []
    
    def _init_db(self):
        """Initialize cost tracking database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS api_calls (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP,
                provider TEXT,
                model TEXT,
                prompt TEXT,
                response TEXT,
                input_tokens INTEGER,
                output_tokens INTEGER,
                cost REAL,
                cache_hit BOOLEAN,
                task_type TEXT
            )
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_timestamp ON api_calls(timestamp)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_model ON api_calls(model)
        """)
        conn.commit()
        conn.close()
    
    def log_call(self, call: APICall) -> int:
        """Log an API call."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO api_calls 
            (timestamp, provider, model, prompt, response, input_tokens, 
             output_tokens, cost, cache_hit, task_type)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (call.timestamp.isoformat(), call.provider.value, call.model, call.prompt, 
              call.response, call.input_tokens, call.output_tokens, 
              call.cost, call.cache_hit, call.task_type))
        call_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Check for cost spikes
        self._check_cost_alerts()
        
        return call_id
    
    def get_costs(self, period: str = 'day', hours: int = 24) -> Dict[str, Any]:
        """Get cost statistics for a period."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        since = (datetime.now() - timedelta(hours=hours)).isoformat()
        
        # Total cost
        cursor.execute("""
            SELECT SUM(cost), COUNT(*), SUM(input_tokens), SUM(output_tokens)
            FROM api_calls WHERE timestamp > ?
        """, (since,))
        total_cost, total_calls, input_tokens, output_tokens = cursor.fetchone()
        
        # By model
        cursor.execute("""
            SELECT model, SUM(cost), COUNT(*), AVG(cost)
            FROM api_calls WHERE timestamp > ?
            GROUP BY model ORDER BY SUM(cost) DESC
        """, (since,))
        by_model = cursor.fetchall()
        
        # By task type
        cursor.execute("""
            SELECT task_type, SUM(cost), COUNT(*)
            FROM api_calls WHERE timestamp > ? AND task_type IS NOT NULL
            GROUP BY task_type ORDER BY SUM(cost) DESC
        """, (since,))
        by_task = cursor.fetchall()
        
        # Hourly trend
        cursor.execute("""
            SELECT strftime('%Y-%m-%d %H:00', timestamp) as hour, SUM(cost)
            FROM api_calls WHERE timestamp > ?
            GROUP BY hour ORDER BY hour
        """, (since,))
        hourly = cursor.fetchall()
        
        # Cache hit rate
        cursor.execute("""
            SELECT COUNT(*) as total,
                   SUM(CASE WHEN cache_hit THEN 1 ELSE 0 END) as hits
            FROM api_calls WHERE timestamp > ?
        """, (since,))
        total, hits = cursor.fetchone()
        cache_hit_rate = (hits / total * 100) if total > 0 else 0
        
        conn.close()
        
        return {
            'period': period,
            'hours': hours,
            'total_cost': total_cost or 0,
            'total_calls': total_calls or 0,
            'input_tokens': input_tokens or 0,
            'output_tokens': output_tokens or 0,
            'cache_hit_rate': cache_hit_rate,
            'by_model': [{'model': m, 'cost': c, 'calls': n, 'avg': a} 
                        for m, c, n, a in by_model],
            'by_task': [{'task': t, 'cost': c, 'calls': n} 
                       for t, c, n in by_task],
            'hourly_trend': [{'hour': h, 'cost': c} for h, c in hourly]
        }
    
    def _check_cost_alerts(self):
        """Check for cost threshold violations."""
        periods = [
            ('hourly', 1),
            ('daily', 24),
            ('monthly', 720)  # ~30 days
        ]
        
        for period_name, hours in periods:
            costs = self.get_costs(period=period_name, hours=hours)
            threshold = self.alert_thresholds.get(period_name, float('inf'))
            
            if costs['total_cost'] > threshold:
                alert = CostAlert(
                    timestamp=datetime.now(),
                    alert_type=f'{period_name}_threshold',
                    message=f"{period_name.capitalize()} cost ${costs['total_cost']:.2f} exceeds threshold ${threshold:.2f}",
                    current_cost=costs['total_cost'],
                    threshold=threshold,
                    severity='critical' if costs['total_cost'] > threshold * 1.5 else 'warning'
                )
                self.alerts.append(alert)
                print(f"⚠️  ALERT: {alert.message}")
    
    def get_recent_alerts(self, hours: int = 24) -> List[CostAlert]:
        """Get recent alerts."""
        cutoff = datetime.now() - timedelta(hours=hours)
        return [a for a in self.alerts if a.timestamp > cutoff]


class ModelOptimizer:
    """Suggests optimal model choices based on task and cost."""
    
    @staticmethod
    def suggest_alternatives(current_model: str, task_type: str, 
                           max_cost_increase: float = 0.0) -> List[Dict[str, Any]]:
        """Suggest alternative models for a task."""
        if current_model not in MODEL_CONFIGS:
            return []
        
        current_config = MODEL_CONFIGS[current_model]
        alternatives = []
        
        for model_name, config in MODEL_CONFIGS.items():
            if model_name == current_model:
                continue
            
            # Calculate cost difference (approximate)
            avg_current_cost = (current_config.input_cost_per_1k + current_config.output_cost_per_1k) / 2
            avg_alternative_cost = (config.input_cost_per_1k + config.output_cost_per_1k) / 2
            cost_ratio = avg_alternative_cost / avg_current_cost
            
            # Only suggest if cost is lower or within acceptable increase
            if cost_ratio <= 1.0 + max_cost_increase:
                quality_diff = config.quality_tier - current_config.quality_tier
                
                alternatives.append({
                    'model': model_name,
                    'provider': config.provider.value,
                    'cost_ratio': cost_ratio,
                    'cost_savings': (1 - cost_ratio) * 100,
                    'quality_tier': config.quality_tier,
                    'quality_change': quality_diff,
                    'recommendation': ModelOptimizer._get_recommendation(
                        cost_ratio, quality_diff, task_type
                    )
                })
        
        # Sort by cost savings
        alternatives.sort(key=lambda x: x['cost_savings'], reverse=True)
        return alternatives
    
    @staticmethod
    def _get_recommendation(cost_ratio: float, quality_diff: int, task_type: str) -> str:
        """Generate recommendation text."""
        if cost_ratio < 0.5 and quality_diff <= 1:
            return f"Highly recommended for {task_type} - significant cost savings with minimal quality impact"
        elif cost_ratio < 0.7 and quality_diff == 0:
            return f"Good alternative - same quality tier at lower cost"
        elif cost_ratio < 0.8:
            return f"Consider for non-critical {task_type} tasks"
        else:
            return "Marginal savings"
    
    @staticmethod
    def classify_task(prompt: str) -> str:
        """Classify task type from prompt."""
        prompt_lower = prompt.lower()
        
        if any(word in prompt_lower for word in ['write', 'create', 'generate', 'compose']):
            return 'generation'
        elif any(word in prompt_lower for word in ['summarize', 'summary', 'tldr']):
            return 'summarization'
        elif any(word in prompt_lower for word in ['translate', 'translation']):
            return 'translation'
        elif any(word in prompt_lower for word in ['code', 'function', 'debug', 'fix']):
            return 'coding'
        elif any(word in prompt_lower for word in ['analyze', 'analysis', 'explain']):
            return 'analysis'
        elif any(word in prompt_lower for word in ['classify', 'categorize', 'label']):
            return 'classification'
        else:
            return 'general'


class AIAPIOptimizer:
    """Main optimizer class that coordinates all components."""
    
    def __init__(self):
        self.cache = CacheManager()
        self.tracker = CostTracker()
        self.stats = {
            'total_calls': 0,
            'cache_hits': 0,
            'total_saved': 0.0
        }
    
    def process_request(self, prompt: str, model: str, 
                       input_tokens: int, output_tokens: int,
                       enable_cache: bool = True) -> Dict[str, Any]:
        """Process an API request with optimization."""
        task_type = ModelOptimizer.classify_task(prompt)
        
        # Try cache first
        cached_response = None
        cache_hit = False
        
        if enable_cache:
            cached_response = self.cache.get(prompt, model, task_type)
            if cached_response:
                cache_hit = True
                self.stats['cache_hits'] += 1
        
        # Calculate cost
        if model in MODEL_CONFIGS:
            config = MODEL_CONFIGS[model]
            cost = (input_tokens / 1000 * config.input_cost_per_1k + 
                   output_tokens / 1000 * config.output_cost_per_1k)
        else:
            cost = 0.0
        
        # Log the call
        call = APICall(
            id=None,
            timestamp=datetime.now(),
            provider=MODEL_CONFIGS[model].provider if model in MODEL_CONFIGS else AIProvider.OPENAI,
            model=model,
            prompt=prompt[:500],  # Truncate for storage
            response=cached_response or "...",
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=cost if not cache_hit else 0.0,
            cache_hit=cache_hit,
            task_type=task_type
        )
        
        call_id = self.tracker.log_call(call)
        
        # Cache the response if it wasn't cached
        if not cache_hit and enable_cache:
            # In real implementation, this would be the actual response
            self.cache.set(prompt, model, "response", output_tokens, cost, task_type)
        
        # Get model suggestions
        alternatives = ModelOptimizer.suggest_alternatives(model, task_type)
        
        self.stats['total_calls'] += 1
        if cache_hit:
            self.stats['total_saved'] += cost
        
        return {
            'call_id': call_id,
            'cache_hit': cache_hit,
            'cost': cost,
            'cost_saved': cost if cache_hit else 0.0,
            'task_type': task_type,
            'alternatives': alternatives[:3],  # Top 3 suggestions
            'cached_response': cached_response
        }
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get comprehensive dashboard data."""
        return {
            'costs': {
                'last_hour': self.tracker.get_costs('hour', 1),
                'last_24h': self.tracker.get_costs('day', 24),
                'last_7d': self.tracker.get_costs('week', 168),
                'last_30d': self.tracker.get_costs('month', 720)
            },
            'cache': self.cache.get_stats(),
            'alerts': [
                {
                    'timestamp': a.timestamp.isoformat(),
                    'type': a.alert_type,
                    'message': a.message,
                    'severity': a.severity
                }
                for a in self.tracker.get_recent_alerts()
            ],
            'stats': self.stats
        }
    
    def get_optimization_report(self) -> str:
        """Generate optimization recommendations report."""
        dashboard = self.get_dashboard_data()
        costs_24h = dashboard['costs']['last_24h']
        cache_stats = dashboard['cache']
        
        report = []
        report.append("=" * 60)
        report.append("AI API COST OPTIMIZATION REPORT")
        report.append("=" * 60)
        report.append("")
        
        # Cost summary
        report.append("📊 COST SUMMARY (Last 24 Hours)")
        report.append(f"  Total Spend: ${costs_24h['total_cost']:.2f}")
        report.append(f"  Total Calls: {costs_24h['total_calls']}")
        report.append(f"  Total Tokens: {costs_24h['input_tokens'] + costs_24h['output_tokens']:,}")
        report.append("")
        
        # Top models by cost
        if costs_24h['by_model']:
            report.append("💰 TOP MODELS BY COST")
            for item in costs_24h['by_model'][:5]:
                report.append(f"  {item['model']}: ${item['cost']:.2f} ({item['calls']} calls)")
            report.append("")
        
        # Cache performance
        report.append("⚡ CACHE PERFORMANCE")
        report.append(f"  Hit Rate: {costs_24h['cache_hit_rate']:.1f}%")
        report.append(f"  Total Savings: ${cache_stats['total_cost_saved']:.2f}")
        report.append(f"  Cache Entries: {cache_stats['total_entries']}")
        report.append("")
        
        # Recommendations
        report.append("💡 OPTIMIZATION RECOMMENDATIONS")
        
        if costs_24h['cache_hit_rate'] < 30:
            report.append("  ⚠️  Low cache hit rate - consider:")
            report.append("     - Increase cache TTL for common queries")
            report.append("     - Normalize similar prompts before caching")
        
        if costs_24h['by_model']:
            most_expensive = costs_24h['by_model'][0]
            if most_expensive['model'] in MODEL_CONFIGS:
                alts = ModelOptimizer.suggest_alternatives(most_expensive['model'], 'general')
                if alts:
                    report.append(f"  💡 For {most_expensive['model']} tasks, consider:")
                    for alt in alts[:2]:
                        report.append(f"     - {alt['model']}: {alt['cost_savings']:.0f}% cost savings")
        
        # Alerts
        if dashboard['alerts']:
            report.append("")
            report.append("⚠️  RECENT ALERTS")
            for alert in dashboard['alerts'][-5:]:
                report.append(f"  [{alert['severity'].upper()}] {alert['message']}")
        
        report.append("")
        report.append("=" * 60)
        
        return "\n".join(report)


def main():
    """Demo the optimizer."""
    optimizer = AIAPIOptimizer()
    
    # Simulate some API calls
    print("Simulating API calls...\n")
    
    test_calls = [
        ("Write a poem about coding", "gpt-4-turbo", 50, 200),
        ("Summarize this article", "claude-sonnet-4", 1000, 150),
        ("Write a poem about coding", "gpt-4-turbo", 50, 200),  # Duplicate for cache
        ("Debug this Python function", "claude-opus-4", 500, 300),
        ("Translate to Spanish", "gpt-3.5-turbo", 100, 120),
        ("Classify this email", "claude-haiku-4", 200, 50),
    ]
    
    for prompt, model, input_tokens, output_tokens in test_calls:
        result = optimizer.process_request(prompt, model, input_tokens, output_tokens)
        print(f"Prompt: {prompt[:40]}...")
        print(f"Model: {model}")
        print(f"Cost: ${result['cost']:.4f}")
        print(f"Cache Hit: {result['cache_hit']}")
        if result['alternatives']:
            print(f"Alternative: {result['alternatives'][0]['model']} "
                  f"({result['alternatives'][0]['cost_savings']:.0f}% savings)")
        print()
    
    # Print report
    print("\n" + optimizer.get_optimization_report())
    
    # Print dashboard data
    dashboard = optimizer.get_dashboard_data()
    print("\n💾 Cache Statistics:")
    print(json.dumps(dashboard['cache'], indent=2))


if __name__ == "__main__":
    main()
