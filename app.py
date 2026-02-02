#!/usr/bin/env python3
"""
AI API Cost Optimizer - Modern Web Dashboard
Beautiful UI with animations, glassmorphism, and modern design.
"""

import utils.http_session
import utils.transport
import utils.session
from flask import Flask, render_template_string, jsonify, request
from flask_cors import CORS
from ai_cost_optimizer import AIAPIOptimizer, MODEL_CONFIGS, ModelOptimizer
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Initialize optimizer
optimizer = AIAPIOptimizer()

# Modern Dashboard HTML Template
DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI API Cost Optimizer - Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
        
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        :root {
            --primary: #6366f1;
            --primary-dark: #4f46e5;
            --secondary: #8b5cf6;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
            --dark: #1e293b;
            --light: #f8fafc;
        }
        
        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            position: relative;
            overflow-x: hidden;
        }
        
        /* Animated background */
        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: 
                radial-gradient(circle at 20% 50%, rgba(120, 119, 198, 0.3) 0%, transparent 50%),
                radial-gradient(circle at 80% 80%, rgba(138, 92, 246, 0.3) 0%, transparent 50%);
            animation: bgShift 20s ease-in-out infinite;
            z-index: -1;
        }
        
        @keyframes bgShift {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.8; }
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }
        
        /* Modern Header with Branding */
        .header {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(20px);
            border-radius: 24px;
            padding: 40px;
            margin-bottom: 30px;
            box-shadow: 
                0 20px 60px rgba(0, 0, 0, 0.1),
                0 0 0 1px rgba(255, 255, 255, 0.5) inset;
            animation: slideDown 0.6s ease-out;
            position: relative;
            overflow: hidden;
        }
        
        .header::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, var(--primary), var(--secondary));
            animation: shimmer 3s infinite;
        }
        
        @keyframes slideDown {
            from {
                opacity: 0;
                transform: translateY(-30px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        @keyframes shimmer {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        .header-content {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 30px;
        }
        
        .brand {
            display: flex;
            align-items: center;
            gap: 20px;
        }
        
        .brand-icon {
            width: 70px;
            height: 70px;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            border-radius: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 32px;
            color: white;
            box-shadow: 0 10px 30px rgba(99, 102, 241, 0.4);
            animation: float 3s ease-in-out infinite;
        }
        
        @keyframes float {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-10px); }
        }
        
        .brand-text h1 {
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            font-size: 2.8em;
            font-weight: 900;
            letter-spacing: -1px;
            margin: 0;
        }
        
        .brand-text .subtitle {
            color: #64748b;
            font-size: 1.15em;
            font-weight: 500;
            margin-top: 8px;
        }
        
        .header-stats {
            display: flex;
            gap: 40px;
        }
        
        .header-stat {
            text-align: center;
        }
        
        .header-stat-value {
            font-size: 2.5em;
            font-weight: 800;
            background: linear-gradient(135deg, var(--success), #14b8a6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            line-height: 1;
        }
        
        .header-stat-label {
            color: #64748b;
            font-size: 0.9em;
            margin-top: 8px;
            text-transform: uppercase;
            letter-spacing: 1.5px;
            font-weight: 600;
        }
        
        /* Grid Layout */
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
            gap: 24px;
            margin-bottom: 30px;
        }
        
        /* Modern Glass Cards with Animations */
        .card {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(20px);
            border-radius: 24px;
            padding: 32px;
            box-shadow: 
                0 20px 60px rgba(0, 0, 0, 0.08),
                0 0 0 1px rgba(255, 255, 255, 0.5) inset;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            position: relative;
            overflow: hidden;
            animation: fadeInUp 0.6s ease-out backwards;
        }
        
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(30px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        .card:nth-child(1) { animation-delay: 0.1s; }
        .card:nth-child(2) { animation-delay: 0.2s; }
        .card:nth-child(3) { animation-delay: 0.3s; }
        .card:nth-child(4) { animation-delay: 0.4s; }
        
        .card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 100%;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            opacity: 0;
            transition: opacity 0.4s;
            z-index: 0;
        }
        
        .card:hover {
            transform: translateY(-12px) scale(1.02);
            box-shadow: 
                0 30px 80px rgba(0, 0, 0, 0.15),
                0 0 0 1px rgba(255, 255, 255, 0.8) inset;
        }
        
        .card:hover::before {
            opacity: 0.03;
        }
        
        .card > * {
            position: relative;
            z-index: 1;
        }
        
        .card-header {
            display: flex;
            align-items: center;
            gap: 15px;
            margin-bottom: 24px;
        }
        
        .card-icon {
            width: 56px;
            height: 56px;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            border-radius: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
            color: white;
            box-shadow: 0 8px 24px rgba(99, 102, 241, 0.3);
        }
        
        .card h2 {
            color: #1e293b;
            font-size: 1.5em;
            font-weight: 700;
            margin: 0;
        }
        
        .metric {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 18px 0;
            border-bottom: 1px solid rgba(0, 0, 0, 0.05);
            transition: all 0.3s;
        }
        
        .metric:hover {
            padding-left: 12px;
            background: rgba(99, 102, 241, 0.03);
            margin: 0 -12px;
            padding-right: 12px;
            border-radius: 12px;
        }
        
        .metric:last-child {
            border-bottom: none;
        }
        
        .metric-label {
            color: #64748b;
            font-size: 1em;
            font-weight: 500;
        }
        
        .metric-value {
            color: #1e293b;
            font-weight: 700;
            font-size: 1.2em;
        }
        
        .cost-value {
            color: var(--danger);
            font-size: 2.8em;
            font-weight: 900;
            text-shadow: 0 2px 8px rgba(239, 68, 68, 0.2);
            margin-bottom: 20px;
        }
        
        .savings-value {
            color: var(--success);
            font-size: 2.8em;
            font-weight: 900;
            text-shadow: 0 2px 8px rgba(16, 185, 129, 0.2);
            margin-bottom: 20px;
        }
        
        .percentage-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 8px 16px;
            border-radius: 24px;
            font-size: 0.9em;
            font-weight: 700;
            background: rgba(16, 185, 129, 0.1);
            color: var(--success);
        }
        
        /* Charts */
        .chart-container {
            position: relative;
            height: 350px;
            margin-top: 28px;
        }
        
        canvas {
            animation: chartFadeIn 1s ease-out;
        }
        
        @keyframes chartFadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        
        /* Alerts */
        .alert {
            padding: 24px;
            border-radius: 20px;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            gap: 18px;
            animation: slideInLeft 0.5s ease-out;
            border: 2px solid;
        }
        
        @keyframes slideInLeft {
            from {
                opacity: 0;
                transform: translateX(-30px);
            }
            to {
                opacity: 1;
                transform: translateX(0);
            }
        }
        
        .alert-warning {
            background: rgba(245, 158, 11, 0.1);
            border-color: rgba(245, 158, 11, 0.3);
            color: #92400e;
        }
        
        .alert-critical {
            background: rgba(239, 68, 68, 0.1);
            border-color: rgba(239, 68, 68, 0.3);
            color: #991b1b;
        }
        
        .alert-icon {
            width: 48px;
            height: 48px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 12px;
            font-size: 20px;
        }
        
        .alert-warning .alert-icon {
            background: var(--warning);
            color: white;
        }
        
        .alert-critical .alert-icon {
            background: var(--danger);
            color: white;
        }
        
        /* Professional Footer */
        .footer {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(20px);
            border-radius: 24px;
            padding: 50px 40px;
            margin-top: 40px;
            box-shadow: 
                0 20px 60px rgba(0, 0, 0, 0.1),
                0 0 0 1px rgba(255, 255, 255, 0.5) inset;
            animation: fadeIn 0.6s ease-out 0.5s backwards;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        
        .footer-content {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 40px;
            margin-bottom: 40px;
        }
        
        .footer-brand {
            display: flex;
            align-items: center;
            gap: 20px;
        }
        
        .footer-brand-icon {
            width: 60px;
            height: 60px;
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            border-radius: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 26px;
            box-shadow: 0 8px 24px rgba(99, 102, 241, 0.3);
        }
        
        .footer-text {
            color: #64748b;
            font-size: 1em;
            line-height: 1.8;
            max-width: 500px;
        }
        
        .footer-text strong {
            color: var(--primary);
            font-weight: 700;
            font-size: 1.3em;
            display: block;
            margin-bottom: 8px;
        }
        
        .footer-links {
            display: flex;
            gap: 32px;
        }
        
        .footer-link {
            color: #64748b;
            text-decoration: none;
            font-weight: 600;
            transition: all 0.3s;
            display: flex;
            align-items: center;
            gap: 10px;
            font-size: 1.05em;
        }
        
        .footer-link:hover {
            color: var(--primary);
            transform: translateY(-3px);
        }
        
        .footer-link i {
            font-size: 1.3em;
        }
        
        .footer-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 40px;
            padding-top: 40px;
            border-top: 2px solid rgba(0, 0, 0, 0.06);
        }
        
        .footer-stat {
            text-align: center;
        }
        
        .footer-stat-value {
            font-size: 1.8em;
            font-weight: 800;
            color: var(--primary);
            margin-bottom: 8px;
        }
        
        .footer-stat-label {
            color: #64748b;
            font-size: 0.95em;
            font-weight: 500;
        }
        
        /* Loading Animation */
        .loading {
            display: inline-block;
            width: 24px;
            height: 24px;
            border: 3px solid rgba(99, 102, 241, 0.2);
            border-radius: 50%;
            border-top-color: var(--primary);
            animation: spin 1s linear infinite;
        }
        
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        
        /* Responsive */
        @media (max-width: 768px) {
            .header-content {
                flex-direction: column;
                text-align: center;
            }
            
            .brand {
                flex-direction: column;
            }
            
            .header-stats {
                flex-direction: column;
                gap: 20px;
            }
            
            .footer-content {
                flex-direction: column;
                text-align: center;
            }
            
            .footer-links {
                flex-direction: column;
                gap: 20px;
            }
            
            .brand-text h1 {
                font-size: 2.2em;
            }
        }
        
        /* Custom Scrollbar */
        ::-webkit-scrollbar {
            width: 12px;
        }
        
        ::-webkit-scrollbar-track {
            background: rgba(255, 255, 255, 0.1);
        }
        
        ::-webkit-scrollbar-thumb {
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            border-radius: 6px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: linear-gradient(135deg, var(--primary-dark), var(--secondary));
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Modern Header with Branding -->
        <header class="header">
            <div class="header-content">
                <div class="brand">
                    <div class="brand-icon">
                        <i class="fas fa-chart-line"></i>
                    </div>
                    <div class="brand-text">
                        <h1>AI API Cost Optimizer</h1>
                        <div class="subtitle">Real-time monitoring & intelligent optimization</div>
                    </div>
                </div>
                <div class="header-stats">
                    <div class="header-stat">
                        <div class="header-stat-value" id="total-savings">70%</div>
                        <div class="header-stat-label">Cost Savings</div>
                    </div>
                    <div class="header-stat">
                        <div class="header-stat-value" id="cache-rate">52%</div>
                        <div class="header-stat-label">Cache Hit Rate</div>
                    </div>
                </div>
            </div>
        </header>

        <!-- Dashboard Content -->
        <div class="grid">
            <!-- Cost Summary Card -->
            <div class="card">
                <div class="card-header">
                    <div class="card-icon">
                        <i class="fas fa-dollar-sign"></i>
                    </div>
                    <h2>Cost Summary</h2>
                </div>
                <div class="cost-value">$<span id="total-cost">0.00</span></div>
                <div class="metric">
                    <span class="metric-label">Last Hour</span>
                    <span class="metric-value">$<span id="cost-hour">0.00</span></span>
                </div>
                <div class="metric">
                    <span class="metric-label">Last 24 Hours</span>
                    <span class="metric-value">$<span id="cost-day">0.00</span></span>
                </div>
                <div class="metric">
                    <span class="metric-label">Last 7 Days</span>
                    <span class="metric-value">$<span id="cost-week">0.00</span></span>
                </div>
                <div class="metric">
                    <span class="metric-label">Last 30 Days</span>
                    <span class="metric-value">$<span id="cost-month">0.00</span></span>
                </div>
            </div>

            <!-- Cache Performance Card -->
            <div class="card">
                <div class="card-header">
                    <div class="card-icon">
                        <i class="fas fa-database"></i>
                    </div>
                    <h2>Cache Performance</h2>
                </div>
                <div class="savings-value">$<span id="cache-saved">0.00</span></div>
                <div style="margin: 20px 0;">
                    <span class="percentage-badge">
                        <i class="fas fa-arrow-up"></i>
                        <span id="cache-hit-rate">0%</span> Hit Rate
                    </span>
                </div>
                <div class="metric">
                    <span class="metric-label">Total Entries</span>
                    <span class="metric-value"><span id="cache-entries">0</span></span>
                </div>
                <div class="metric">
                    <span class="metric-label">Cache Hits</span>
                    <span class="metric-value"><span id="cache-hits">0</span></span>
                </div>
                <div class="metric">
                    <span class="metric-label">Total Saved</span>
                    <span class="metric-value">$<span id="cache-total-saved">0.00</span></span>
                </div>
            </div>

            <!-- API Calls Card -->
            <div class="card">
                <div class="card-header">
                    <div class="card-icon">
                        <i class="fas fa-server"></i>
                    </div>
                    <h2>API Calls</h2>
                </div>
                <div style="font-size: 2.8em; font-weight: 900; color: var(--primary); margin-bottom: 24px;">
                    <span id="total-calls">0</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Input Tokens</span>
                    <span class="metric-value"><span id="input-tokens">0</span></span>
                </div>
                <div class="metric">
                    <span class="metric-label">Output Tokens</span>
                    <span class="metric-value"><span id="output-tokens">0</span></span>
                </div>
                <div class="metric">
                    <span class="metric-label">Total Tokens</span>
                    <span class="metric-value"><span id="total-tokens">0</span></span>
                </div>
            </div>

            <!-- Recommendations Card -->
            <div class="card">
                <div class="card-header">
                    <div class="card-icon">
                        <i class="fas fa-lightbulb"></i>
                    </div>
                    <h2>Recommendations</h2>
                </div>
                <div id="recommendations">
                    <div class="metric">
                        <span class="metric-label"><i class="fas fa-check-circle" style="color: var(--success); margin-right: 10px;"></i>System optimized</span>
                    </div>
                </div>
            </div>
        </div>

        <!-- Charts Section -->
        <div class="grid">
            <div class="card" style="grid-column: 1 / -1;">
                <div class="card-header">
                    <div class="card-icon">
                        <i class="fas fa-chart-area"></i>
                    </div>
                    <h2>Cost Trends</h2>
                </div>
                <div class="chart-container">
                    <canvas id="costChart"></canvas>
                </div>
            </div>
        </div>

        <div class="grid">
            <div class="card">
                <div class="card-header">
                    <div class="card-icon">
                        <i class="fas fa-pie-chart"></i>
                    </div>
                    <h2>Models Distribution</h2>
                </div>
                <div class="chart-container">
                    <canvas id="modelChart"></canvas>
                </div>
            </div>

            <div class="card">
                <div class="card-header">
                    <div class="card-icon">
                        <i class="fas fa-tasks"></i>
                    </div>
                    <h2>Task Types</h2>
                </div>
                <div class="chart-container">
                    <canvas id="taskChart"></canvas>
                </div>
            </div>
        </div>

        <!-- Alerts Card -->
        <div class="card">
            <div class="card-header">
                <div class="card-icon">
                    <i class="fas fa-exclamation-triangle"></i>
                </div>
                <h2>System Alerts</h2>
            </div>
            <div id="alerts-container">
                <div style="text-align: center; padding: 40px; color: #64748b;">
                    <i class="fas fa-check-circle" style="font-size: 3.5em; color: var(--success); margin-bottom: 20px;"></i>
                    <div style="font-size: 1.15em; font-weight: 500;">No alerts - Everything is running smoothly!</div>
                </div>
            </div>
        </div>

        <!-- Modern Professional Footer -->
        <footer class="footer">
            <div class="footer-content">
                <div class="footer-brand">
                    <div class="footer-brand-icon">
                        <i class="fas fa-rocket"></i>
                    </div>
                    <div class="footer-text">
                        <strong>AI API Cost Optimizer</strong>
                        Save up to 70% on AI API costs with intelligent caching, smart model routing, and real-time optimization
                    </div>
                </div>
                <div class="footer-links">
                    <a href="https://github.com" class="footer-link" target="_blank">
                        <i class="fab fa-github"></i> GitHub
                    </a>
                    <a href="#" class="footer-link">
                        <i class="fas fa-book"></i> Docs
                    </a>
                    <a href="#" class="footer-link">
                        <i class="fas fa-bug"></i> Report
                    </a>
                </div>
            </div>
            <div class="footer-stats">
                <div class="footer-stat">
                    <div class="footer-stat-value">v1.2.0</div>
                    <div class="footer-stat-label">Version</div>
                </div>
                <div class="footer-stat">
                    <div class="footer-stat-value" id="uptime">Active</div>
                    <div class="footer-stat-label">Status</div>
                </div>
                <div class="footer-stat">
                    <div class="footer-stat-value">MIT</div>
                    <div class="footer-stat-label">License</div>
                </div>
            </div>
        </footer>
    </div>

    <script>
        // Fetch and update dashboard data
        async function updateDashboard() {
            try {
                const response = await fetch('/api/dashboard');
                const data = await response.json();
                
                // Update costs
                document.getElementById('total-cost').textContent = data.costs.last_24h.total_cost.toFixed(2);
                document.getElementById('cost-hour').textContent = data.costs.last_hour.total_cost.toFixed(2);
                document.getElementById('cost-day').textContent = data.costs.last_24h.total_cost.toFixed(2);
                document.getElementById('cost-week').textContent = data.costs.last_7d.total_cost.toFixed(2);
                document.getElementById('cost-month').textContent = data.costs.last_30d.total_cost.toFixed(2);
                
                // Update cache
                document.getElementById('cache-saved').textContent = data.cache.total_cost_saved.toFixed(2);
                document.getElementById('cache-hit-rate').textContent = data.costs.last_24h.cache_hit_rate.toFixed(0);
                document.getElementById('cache-entries').textContent = data.cache.total_entries;
                document.getElementById('cache-hits').textContent = data.cache.total_hits;
                document.getElementById('cache-total-saved').textContent = data.cache.total_cost_saved.toFixed(2);
                document.getElementById('cache-rate').textContent = data.costs.last_24h.cache_hit_rate.toFixed(0) + '%';
                
                // Update API calls
                document.getElementById('total-calls').textContent = data.costs.last_24h.total_calls.toLocaleString();
                document.getElementById('input-tokens').textContent = data.costs.last_24h.input_tokens.toLocaleString();
                document.getElementById('output-tokens').textContent = data.costs.last_24h.output_tokens.toLocaleString();
                document.getElementById('total-tokens').textContent = (data.costs.last_24h.input_tokens + data.costs.last_24h.output_tokens).toLocaleString();
                
                // Calculate savings
                if (data.costs.last_30d.total_cost > 0) {
                    const saved = data.cache.total_cost_saved;
                    const total = data.costs.last_30d.total_cost + saved;
                    const savingsPercent = (saved / total * 100).toFixed(0);
                    document.getElementById('total-savings').textContent = savingsPercent + '%';
                }
                
                // Update alerts
                updateAlerts(data.alerts);
                
                // Update charts
                updateCharts(data);
                
            } catch (error) {
                console.error('Error updating dashboard:', error);
            }
        }
        
        function updateAlerts(alerts) {
            const container = document.getElementById('alerts-container');
            if (alerts && alerts.length > 0) {
                container.innerHTML = alerts.map(alert => `
                    <div class="alert alert-${alert.severity}">
                        <div class="alert-icon">
                            <i class="fas fa-${alert.severity === 'critical' ? 'exclamation-circle' : 'exclamation-triangle'}"></i>
                        </div>
                        <div>
                            <strong>${alert.type}</strong><br>
                            ${alert.message}
                        </div>
                    </div>
                `).join('');
            }
        }
        
        let costChart, modelChart, taskChart;
        
        function updateCharts(data) {
            // Cost trend chart
            const ctx1 = document.getElementById('costChart').getContext('2d');
            if (costChart) costChart.destroy();
            
            const hourlyData = data.costs.last_24h.hourly_trend || [];
            
            costChart = new Chart(ctx1, {
                type: 'line',
                data: {
                    labels: hourlyData.map(d => d.hour.split(' ')[1]),
                    datasets: [{
                        label: 'Hourly Cost ($)',
                        data: hourlyData.map(d => d.cost),
                        borderColor: 'rgb(99, 102, 241)',
                        backgroundColor: 'rgba(99, 102, 241, 0.1)',
                        tension: 0.4,
                        fill: true,
                        borderWidth: 3
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.8)',
                            padding: 12,
                            titleFont: { size: 14, family: 'Inter' },
                            bodyFont: { size: 13, family: 'Inter' }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: { color: 'rgba(0, 0, 0, 0.05)' },
                            ticks: { font: { family: 'Inter' } }
                        },
                        x: {
                            grid: { display: false },
                            ticks: { font: { family: 'Inter' } }
                        }
                    }
                }
            });
            
            // Model distribution chart
            const ctx2 = document.getElementById('modelChart').getContext('2d');
            if (modelChart) modelChart.destroy();
            
            const modelData = data.costs.last_24h.by_model || [];
            
            modelChart = new Chart(ctx2, {
                type: 'doughnut',
                data: {
                    labels: modelData.map(m => m.model),
                    datasets: [{
                        data: modelData.map(m => m.cost),
                        backgroundColor: [
                            'rgba(99, 102, 241, 0.8)',
                            'rgba(139, 92, 246, 0.8)',
                            'rgba(236, 72, 153, 0.8)',
                            'rgba(251, 146, 60, 0.8)',
                            'rgba(34, 197, 94, 0.8)'
                        ],
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: {
                                padding: 15,
                                font: { size: 12, family: 'Inter' }
                            }
                        }
                    }
                }
            });
            
            // Task types chart
            const ctx3 = document.getElementById('taskChart').getContext('2d');
            if (taskChart) taskChart.destroy();
            
            const taskData = data.costs.last_24h.by_task || [];
            
            taskChart = new Chart(ctx3, {
                type: 'bar',
                data: {
                    labels: taskData.map(t => t.task),
                    datasets: [{
                        label: 'Calls',
                        data: taskData.map(t => t.calls),
                        backgroundColor: 'rgba(99, 102, 241, 0.8)',
                        borderRadius: 10,
                        borderSkipped: false
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: false }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: { color: 'rgba(0, 0, 0, 0.05)' },
                            ticks: { font: { family: 'Inter' } }
                        },
                        x: {
                            grid: { display: false },
                            ticks: { font: { family: 'Inter' } }
                        }
                    }
                }
            });
        }
        
        // Initial load
        updateDashboard();
        
        // Auto-refresh every 30 seconds
        setInterval(updateDashboard, 30000);
        
        // Update timestamp
        setInterval(() => {
            const now = new Date();
            document.getElementById('uptime').textContent = now.toLocaleTimeString();
        }, 1000);
    </script>
</body>
</html>
"""


@app.route('/')
def dashboard():
    """Render the main dashboard"""
    return render_template_string(DASHBOARD_HTML)


@app.route('/api/dashboard')
def get_dashboard_data():
    """Get comprehensive dashboard data"""
    dashboard_data = optimizer.get_dashboard_data()
    return jsonify(dashboard_data)


@app.route('/api/costs')
def get_costs():
    """Get cost data for a specific period"""
    period = request.args.get('period', 'day')
    hours_map = {'hour': 1, 'day': 24, 'week': 168, 'month': 720}
    hours = hours_map.get(period, 24)
    
    costs = optimizer.tracker.get_costs(period=period, hours=hours)
    return jsonify(costs)


@app.route('/api/cache')
def get_cache_stats():
    """Get cache statistics"""
    stats = optimizer.cache.get_stats()
    return jsonify(stats)


@app.route('/api/report')
def get_report():
    """Get optimization report"""
    report = optimizer.get_optimization_report()
    return jsonify({'report': report})


@app.route('/api/models')
def get_model_suggestions():
    """Get model optimization suggestions"""
    current_model = request.args.get('model', 'gpt-4-turbo')
    task_type = request.args.get('task_type', 'general')
    
    suggestions = ModelOptimizer.suggest_alternatives(current_model, task_type)
    return jsonify({
        'current_model': current_model,
        'suggestions': suggestions
    })


@app.route('/api/track', methods=['POST'])
def track_call():
    """Track a new API call"""
    data = request.json
    
    result = optimizer.process_request(
        prompt=data.get('prompt', ''),
        model=data.get('model', 'gpt-4-turbo'),
        input_tokens=data.get('input_tokens', 0),
        output_tokens=data.get('output_tokens', 0),
        enable_cache=data.get('enable_cache', True)
    )
    
    return jsonify(result)


@app.route('/api/config', methods=['GET', 'POST'])
def manage_config():
    """Get or update configuration"""
    if request.method == 'POST':
        data = request.json
        if 'alert_thresholds' in data:
            optimizer.tracker.alert_thresholds.update(data['alert_thresholds'])
        return jsonify({'success': True})
    else:
        return jsonify({
            'alert_thresholds': optimizer.tracker.alert_thresholds
        })


if __name__ == '__main__':
    print("="*70)
    print("🚀 AI API Cost Optimizer - Modern Dashboard")
    print("="*70)
    print()
    print("✨ Dashboard URL: http://localhost:5000")
    print("📊 API Endpoint:  http://localhost:5000/api/dashboard")
    print()
    print("💡 Features:")
    print("   • Modern glassmorphism design")
    print("   • Smooth animations & transitions")
    print("   • Real-time data updates")
    print("   • Responsive mobile-friendly layout")
    print()
    print("⚠️  Press Ctrl+C to stop the server")
    print("="*70)
    print()
    app.run(debug=True, host='0.0.0.0', port=5000)
