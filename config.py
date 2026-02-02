# AI API Cost Optimizer - Configuration File

# Alert Thresholds (in USD)
ALERT_THRESHOLDS = {
    'hourly': 10.0,     # Alert if hourly cost exceeds $10
    'daily': 100.0,     # Alert if daily cost exceeds $100
    'monthly': 2000.0   # Alert if monthly cost exceeds $2000
}

# Cache Settings
CACHE_SETTINGS = {
    'enabled': True,
    'default_ttl_hours': 168,  # 7 days
    'ttl_by_task': {
        'generation': 168,      # 7 days for creative content
        'summarization': 72,    # 3 days for summaries
        'translation': 720,     # 30 days for translations
        'coding': 24,           # 1 day for code (changes frequently)
        'analysis': 48,         # 2 days for analysis
        'classification': 168,  # 7 days for classification
        'general': 168          # 7 days default
    }
}

# Model Selection Preferences
MODEL_PREFERENCES = {
    'auto_optimize': True,      # Automatically suggest cheaper alternatives
    'max_cost_increase': 0.0,   # Only suggest cheaper or same cost models
    'quality_threshold': 3,     # Minimum quality tier (1=best, 5=basic)
}

# Database Settings
DATABASE_SETTINGS = {
    'cost_db': 'ai_costs.db',
    'cache_db': 'ai_cache.db',
}

# Dashboard Settings
DASHBOARD_SETTINGS = {
    'host': '0.0.0.0',
    'port': 5000,
    'debug': False,
    'auto_refresh_seconds': 30,
}

# Task Classification Keywords
TASK_KEYWORDS = {
    'generation': ['write', 'create', 'generate', 'compose', 'draft', 'make'],
    'summarization': ['summarize', 'summary', 'tldr', 'condense', 'brief'],
    'translation': ['translate', 'translation', 'convert language'],
    'coding': ['code', 'function', 'debug', 'fix', 'implement', 'refactor'],
    'analysis': ['analyze', 'analysis', 'explain', 'evaluate', 'assess'],
    'classification': ['classify', 'categorize', 'label', 'tag', 'group'],
}

# Cost Optimization Rules
OPTIMIZATION_RULES = {
    'enable_batch_suggestions': True,  # Suggest batching similar requests
    'warn_on_expensive_models': True,  # Warn when using expensive models
    'suggest_cache_improvements': True, # Suggest cache optimization
    'minimum_savings_threshold': 10,   # Only suggest if savings > 10%
}

# Export Settings
EXPORT_SETTINGS = {
    'formats': ['json', 'csv', 'pdf'],
    'include_charts': True,
    'include_recommendations': True,
}

# Notification Settings (for future implementation)
NOTIFICATION_SETTINGS = {
    'enabled': False,
    'email': {
        'enabled': False,
        'smtp_server': '',
        'smtp_port': 587,
        'from_address': '',
        'to_addresses': [],
    },
    'slack': {
        'enabled': False,
        'webhook_url': '',
    },
    'discord': {
        'enabled': False,
        'webhook_url': '',
    }
}
