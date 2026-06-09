# Anti-Noise Content Filter Module
# File: anti_noise_filter.py
from dataclasses import dataclass, field
from datetime import datetime
import re
from typing import List, Optional

@dataclass
class NewsArticle:
    id: str
    title: str
    summary: str
    source: str
    timestamp: datetime
    tags: List[str] = field(default_factory=list)
    factual_sources: List[str] = field(default_factory=list)
    impact_score: float = 0.0

class AntiNoiseFilter:
    CLICKBAIT_PATTERNS = [
        r"\byou won't believe\b",
        r"\bshocking\b",
        r"\bmust see\b",
        r"\brumor\b",
        r"\bscandal\b",
        r"\bhot tip\b",
        r"\babout to explode\b",
        r"\bthis one stock\b",
        r"\bdouble your money\b",
    ]
    STRUCTURAL_KEYWORDS = [
        "interest rate", "inflation", "CPI", "GDP", "unemployment",
        "nonfarm payroll", "FOMC", "central bank", "earnings report",
        "earnings beat", "earnings miss", "merger", "acquisition",
        "rate hike", "rate cut", "quantitative tightening",
        "balance sheet", "economic growth", "manufacturing PMI",
        "retail sales", "trade balance",
    ]

    def __init__(self, trusted_sources: Optional[List[str]] = None):
        self.trusted_sources = trusted_sources or [
            "fed.gov", "ecb.europa.eu", "imf.org", "reuters.com", "bloomberg.com",
            "wsj.com", "ft.com", "cnbc.com", "investing.com",
        ]
        self.filtered_count = 0

    def is_clickbait(self, article: NewsArticle) -> bool:
        text = f"{article.title} {article.summary}".lower()
        for pattern in self.CLICKBAIT_PATTERNS:
            if re.search(pattern, text):
                return True
        if "breaking" in text and "source" not in article.source.lower():
            return True
        return False

    def is_structural_event(self, article: NewsArticle) -> bool:
        normalized = f"{article.title} {article.summary}".lower()
        for keyword in self.STRUCTURAL_KEYWORDS:
            if keyword.lower() in normalized:
                return True
        return False

    def is_trusted(self, article: NewsArticle) -> bool:
        source_lower = article.source.lower()
        return any(source in source_lower for source in self.trusted_sources)

    def filter_articles(self, articles: List[NewsArticle]) -> List[NewsArticle]:
        approved = []
        for article in articles:
            if self.is_clickbait(article):
                self.filtered_count += 1
                continue
            if not self.is_structural_event(article):
                self.filtered_count += 1
                continue
            if not self.is_trusted(article):
                self.filtered_count += 1
                continue
            approved.append(article)
        return approved

    def should_execute_trade(self, article: NewsArticle, economic_event_tags: Optional[List[str]] = None) -> bool:
        if self.is_clickbait(article):
            return False
        if not self.is_structural_event(article):
            return False
        if not self.is_trusted(article):
            return False
        if economic_event_tags:
            article_tags_lower = [tag.lower() for tag in article.tags]
            return any(tag.lower() in article_tags_lower for tag in economic_event_tags)
        return True

    def get_filtered_article_count(self) -> int:
        return self.filtered_count


# Unyielding Risk Shield Module
# File: risk_shield.py
from dataclasses import dataclass
from decimal import Decimal, ROUND_DOWN
from typing import Literal

MAX_RISK_FRACTION = Decimal("0.01")

@dataclass
class TradeOrder:
    symbol: str
    direction: Literal["long", "short"]
    entry_price: Decimal
    stop_loss: Decimal
    take_profit: Decimal
    quantity: Decimal
    risk_amount: Decimal

class RiskShield:
    @staticmethod
    def calculate_risk_amount(balance: Decimal, risk_fraction: Decimal = MAX_RISK_FRACTION) -> Decimal:
        if risk_fraction > MAX_RISK_FRACTION:
            raise ValueError("Risk fraction exceeds maximum allowed 1%")
        return (balance * risk_fraction).quantize(Decimal("0.01"), rounding=ROUND_DOWN)

    @staticmethod
    def calculate_position_size(balance: Decimal, entry_price: Decimal, stop_loss: Decimal, risk_fraction: Decimal = MAX_RISK_FRACTION) -> Decimal:
        if stop_loss == entry_price:
            raise ValueError("Stop-loss must differ from entry price")
        risk_per_unit = abs(entry_price - stop_loss)
        if risk_per_unit <= Decimal("0"):
            raise ValueError("Invalid stop-loss distance")
        risk_amount = RiskShield.calculate_risk_amount(balance, risk_fraction)
        quantity = (risk_amount / risk_per_unit).quantize(Decimal("0.0001"), rounding=ROUND_DOWN)
        if quantity <= Decimal("0"):
            raise ValueError("Calculated position size is zero; adjust stop-loss or balance")
        return quantity

    @staticmethod
    def enforce_trade_rules(balance: Decimal, entry_price: Decimal, stop_loss: Decimal, take_profit: Decimal, direction: Literal["long", "short"], risk_fraction: Decimal = MAX_RISK_FRACTION) -> TradeOrder:
        if direction not in {"long", "short"}:
            raise ValueError("direction must be either 'long' or 'short'")
        if direction == "long" and not (stop_loss < entry_price < take_profit):
            raise ValueError("Long trades require stop_loss < entry_price < take_profit")
        if direction == "short" and not (take_profit < entry_price < stop_loss):
            raise ValueError("Short trades require take_profit < entry_price < stop_loss")
        quantity = RiskShield.calculate_position_size(balance, entry_price, stop_loss, risk_fraction)
        risk_amount = RiskShield.calculate_risk_amount(balance, risk_fraction)
        return TradeOrder(
            symbol="",
            direction=direction,
            entry_price=entry_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            quantity=quantity,
            risk_amount=risk_amount,
        )


# High-End Dashboard UI
# File: Dashboard.jsx
import React, { useEffect, useMemo, useState } from "react";

const sampleMarkets = [
  { symbol: "XAU/USD", trend: "Bullish", price: "2,036.24", change: "+0.48%" },
  { symbol: "EUR/USD", trend: "Neutral", price: "1.0772", change: "-0.05%" },
  { symbol: "AAPL", trend: "Rally", price: "178.40", change: "+1.15%" },
];

const initialPositions = [
  { id: "GOLD-01", market: "XAU/USD", size: "0.15", status: "Open", pnl: "+0.9%" },
  { id: "FOREX-07", market: "EUR/USD", size: "12k", status: "Open", pnl: "-0.4%" },
  { id: "STOCK-22", market: "AAPL", size: "30", status: "Pending", pnl: "0.0%" },
];

export default function TradingDashboard() {
  const [filteredArticles, setFilteredArticles] = useState(24);
  const [liveTick, setLiveTick] = useState(0);

  useEffect(() => {
    const interval = window.setInterval(() => {
      setLiveTick((current) => current + 1);
      setFilteredArticles((current) => Math.max(21, current + (Math.random() > 0.7 ? 1 : 0)));
    }, 3600);
    return () => window.clearInterval(interval);
  }, []);

  const positions = useMemo(() => initialPositions, []);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8">
        <header className="mb-8 rounded-3xl border border-slate-800 bg-slate-900/80 p-6 shadow-2xl shadow-slate-950/40 backdrop-blur-xl">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <p className="text-xs uppercase tracking-[0.28em] text-cyan-400">Premium Terminal</p>
              <h1 className="mt-2 text-4xl font-semibold tracking-tight text-white">Edrak Trading Command Center</h1>
              <p className="mt-2 max-w-2xl text-slate-400">Live simulated dashboard for Gold, Stocks, and Forex with active risk management and news filtering analytics.</p>
            </div>
            <div className="rounded-3xl bg-slate-950/80 p-5 text-right ring-1 ring-white/10">
              <p className="text-sm uppercase tracking-[0.2em] text-slate-500">Filtered News</p>
              <p className="mt-3 text-4xl font-semibold text-cyan-300">{filteredArticles}</p>
              <p className="mt-1 text-sm text-slate-400">Clickbait and noise filtered this session</p>
            </div>
          </div>
        </header>

        <div className="grid gap-6 xl:grid-cols-[1.25fr_0.75fr]">
          <section className="space-y-6">
            <div className="grid gap-6 sm:grid-cols-2 xl:grid-cols-3">
              {sampleMarkets.map((market) => (
                <div key={market.symbol} className="rounded-3xl border border-slate-800 bg-slate-900/80 p-5 shadow-lg shadow-slate-950/20">
                  <div className="flex items-center justify-between gap-3">
                    <div>
                      <p className="text-xs uppercase tracking-[0.22em] text-slate-500">Market</p>
                      <p className="mt-2 text-2xl font-semibold text-white">{market.symbol}</p>
                    </div>
                    <span className="rounded-full bg-slate-800 px-3 py-1 text-xs uppercase tracking-[0.2em] text-slate-300">{market.trend}</span>
                  </div>
                  <div className="mt-6 flex items-end justify-between">
                    <div>
                      <p className="text-3xl font-semibold text-white">{market.price}</p>
                      <p className="mt-1 text-sm text-slate-400">24h change</p>
                    </div>
                    <p className="rounded-2xl bg-emerald-500/10 px-3 py-1 text-sm font-semibold text-emerald-300">{market.change}</p>
                  </div>
                </div>
              ))}
            </div>

            <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6 shadow-xl shadow-slate-950/20">
              <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="text-sm uppercase tracking-[0.2em] text-slate-500">Simulated Live Chart</p>
                  <h2 className="mt-2 text-2xl font-semibold text-white">Gold Price Action</h2>
                </div>
                <span className="rounded-full bg-cyan-500/10 px-4 py-2 text-sm text-cyan-300 ring-1 ring-cyan-500/20">tick {liveTick}</span>
              </div>
              <div className="mt-6 h-72 rounded-3xl bg-gradient-to-br from-slate-900 via-slate-950 to-slate-900 p-4 shadow-inner shadow-slate-950/40">
                <div className="h-full rounded-3xl border border-slate-800 bg-slate-950"></div>
              </div>
            </div>
          </section>

          <aside className="space-y-6">
            <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6 shadow-xl shadow-slate-950/20">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm uppercase tracking-[0.2em] text-slate-500">Active Positions</p>
                  <h2 className="mt-2 text-2xl font-semibold text-white">Risk Shield Status</h2>
                </div>
                <span className="rounded-full bg-slate-800 px-3 py-1 text-xs uppercase tracking-[0.2em] text-slate-400">1% max risk</span>
              </div>
              <div className="mt-6 space-y-4">
                {positions.map((position) => (
                  <div key={position.id} className="rounded-3xl border border-slate-800 bg-slate-950/80 p-4">
                    <div className="flex items-center justify-between gap-3">
                      <div>
                        <p className="text-sm uppercase tracking-[0.18em] text-slate-500">{position.market}</p>
                        <p className="mt-2 text-lg font-semibold text-white">{position.id}</p>
                      </div>
                      <span className="rounded-full bg-slate-800 px-3 py-1 text-sm text-slate-300">{position.status}</span>
                    </div>
                    <div className="mt-4 flex items-center justify-between text-sm text-slate-400">
                      <p>Size: {position.size}</p>
                      <p>PNL: <span className={position.pnl.startsWith("+") ? "text-emerald-300" : "text-rose-300"}>{position.pnl}</span></p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-3xl border border-slate-800 bg-slate-900/80 p-6 shadow-xl shadow-slate-950/20">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm uppercase tracking-[0.2em] text-slate-500">Analytics</p>
                  <h2 className="mt-2 text-2xl font-semibold text-white">Filtered News Pulse</h2>
                </div>
                <span className="rounded-full bg-cyan-500/10 px-3 py-1 text-sm text-cyan-300">Live</span>
              </div>
              <div className="mt-6 grid gap-4">
                <div className="rounded-3xl bg-slate-950/80 p-4">
                  <p className="text-xs uppercase tracking-[0.2em] text-slate-500">Current cycle</p>
                  <p className="mt-3 text-3xl font-semibold text-white">{filteredArticles}</p>
                  <p className="mt-1 text-sm text-slate-400">articles filtered from noise and baseless rumour</p>
                </div>
                <div className="rounded-3xl bg-slate-950/80 p-4">
                  <p className="text-xs uppercase tracking-[0.2em] text-slate-500">Market watch</p>
                  <p className="mt-3 text-lg font-semibold text-white">Premium dashboard layout with simulated feed and risk validation</p>
                </div>
              </div>
            </div>
          </aside>
        </div>
      </div>
    </div>
  );
}

// ============================================================================
// DASHBOARD.JSX - HIGH-END DARK TRADING TERMINAL FRONTEND
// ============================================================================
// Frontend Dashboard Component with Live Metrics Integration

import React, { useState, useEffect } from 'react';

export default function TradingDashboard() {
  const [capital, setCapital] = useState(125000);
  const [activeTrades, setActiveTrades] = useState(7);
  const [noiseFiltered, setNoiseFiltered] = useState(0);
  const [isLive, setIsLive] = useState(true);
  const [portfolio, setPortfolio] = useState([
    { id: 'BTC/USD', market: 'Spot', size: 2.5, pnl: '+$8,750', status: 'Open', change: '+12.5%' },
    { id: 'ETH/USD', market: 'Futures', size: 15.0, pnl: '+$3,240', status: 'Open', change: '+8.2%' },
    { id: 'AAPL', market: 'Equity', size: 100, pnl: '-$450', status: 'Monitoring', change: '-1.8%' },
  ]);

  // Simulate live noise counter increment
  useEffect(() => {
    const interval = setInterval(() => {
      setNoiseFiltered(prev => prev + Math.floor(Math.random() * 3) + 1);
    }, 2500);
    return () => clearInterval(interval);
  }, []);

  // Simulate capital fluctuation
  useEffect(() => {
    const interval = setInterval(() => {
      setCapital(prev => prev + (Math.random() - 0.5) * 500);
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950 text-white">
      {/* Header Section */}
      <header className="border-b border-slate-800/50 bg-slate-900/50 backdrop-blur-sm sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-6 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
                Edrak Trading Terminal
              </h1>
              <p className="mt-1 text-sm text-slate-400">Anti-Noise Filtered Trading Intelligence</p>
            </div>
            <div className="flex items-center gap-3">
              <div className="w-3 h-3 bg-emerald-500 rounded-full animate-pulse"></div>
              <span className="text-sm font-medium text-emerald-400">{isLive ? 'LIVE' : 'OFFLINE'}</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Dashboard Grid */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* KPI Metrics Row */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          {/* Simulated Capital Card */}
          <div className="rounded-2xl border border-cyan-500/20 bg-gradient-to-br from-slate-900 to-slate-950 p-8 shadow-2xl shadow-cyan-500/10 hover:shadow-cyan-500/20 transition-all duration-300">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">Simulated Capital</p>
                <p className="mt-4 text-4xl font-bold text-cyan-400 font-mono">
                  ${capital.toFixed(0)}
                </p>
                <p className="mt-2 text-xs text-slate-500">Updated in real-time</p>
              </div>
              <div className="w-12 h-12 rounded-full bg-cyan-500/10 flex items-center justify-center border border-cyan-500/30">
                <svg className="w-6 h-6 text-cyan-400" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M8.16 2.75a.75.75 0 01.68 0l10.5 5.25a.75.75 0 010 1.34l-10.5 5.25a.75.75 0 01-.68 0l-10.5-5.25a.75.75 0 010-1.34l10.5-5.25z" />
                </svg>
              </div>
            </div>
            <div className="mt-6 pt-6 border-t border-slate-800">
              <p className="text-xs text-slate-500">Portfolio Value</p>
              <p className="mt-2 text-lg font-semibold text-emerald-400">+$12,490 (+11.1%)</p>
            </div>
          </div>

          {/* Active Trades Card */}
          <div className="rounded-2xl border border-violet-500/20 bg-gradient-to-br from-slate-900 to-slate-950 p-8 shadow-2xl shadow-violet-500/10 hover:shadow-violet-500/20 transition-all duration-300">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">Active Trades</p>
                <p className="mt-4 text-4xl font-bold text-violet-400 font-mono">
                  {activeTrades}
                </p>
                <p className="mt-2 text-xs text-slate-500">Positions open</p>
              </div>
              <div className="w-12 h-12 rounded-full bg-violet-500/10 flex items-center justify-center border border-violet-500/30">
                <svg className="w-6 h-6 text-violet-400" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M3.25 3A2.25 2.25 0 001 5.25v9.5A2.25 2.25 0 003.25 17h13.5A2.25 2.25 0 0019 14.75v-9.5A2.25 2.25 0 0016.75 3H3.25zm0 1.5h13.5c.414 0 .75.336.75.75v9.5a.75.75 0 01-.75.75H3.25a.75.75 0 01-.75-.75v-9.5c0-.414.336-.75.75-.75z" />
                </svg>
              </div>
            </div>
            <div className="mt-6 pt-6 border-t border-slate-800 grid grid-cols-3 gap-3">
              <div>
                <p className="text-xs text-slate-500">Winning</p>
                <p className="mt-1 font-semibold text-emerald-400">5</p>
              </div>
              <div>
                <p className="text-xs text-slate-500">Neutral</p>
                <p className="mt-1 font-semibold text-slate-400">1</p>
              </div>
              <div>
                <p className="text-xs text-slate-500">Losing</p>
                <p className="mt-1 font-semibold text-rose-400">1</p>
              </div>
            </div>
          </div>

          {/* Meaningless Noise Filtered Card - Dynamic Counter */}
          <div className="rounded-2xl border border-rose-500/20 bg-gradient-to-br from-slate-900 to-slate-950 p-8 shadow-2xl shadow-rose-500/10 hover:shadow-rose-500/20 transition-all duration-300">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">Noise Filtered</p>
                <p className="mt-4 text-4xl font-bold text-rose-400 font-mono">
                  {noiseFiltered}
                </p>
                <p className="mt-2 text-xs text-slate-500">Meaningless rumors blocked</p>
              </div>
              <div className="w-12 h-12 rounded-full bg-rose-500/10 flex items-center justify-center border border-rose-500/30 animate-pulse">
                <svg className="w-6 h-6 text-rose-400" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
                </svg>
              </div>
            </div>
            <div className="mt-6 pt-6 border-t border-slate-800">
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-500">Filter Efficiency</span>
                <span className="text-sm font-semibold text-emerald-400">94.7%</span>
              </div>
              <div className="mt-2 h-1 bg-slate-800 rounded-full overflow-hidden">
                <div className="h-full w-11/12 bg-gradient-to-r from-rose-500 to-rose-400 rounded-full"></div>
              </div>
            </div>
          </div>
        </div>

        {/* Portfolio & Analytics Section */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Open Positions */}
          <div className="lg:col-span-2 rounded-2xl border border-slate-800 bg-slate-900/60 backdrop-blur-sm p-8 shadow-xl shadow-slate-950/50">
            <div className="flex items-center justify-between mb-6">
              <div>
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">Portfolio</p>
                <h3 className="mt-2 text-2xl font-bold text-white">Open Positions</h3>
              </div>
              <span className="px-3 py-1 text-xs font-medium rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                {activeTrades} ACTIVE
              </span>
            </div>

            <div className="space-y-3">
              {portfolio.map((pos, idx) => (
                <div key={idx} className="p-4 rounded-xl bg-slate-950/50 border border-slate-800/50 hover:border-slate-700 transition-colors">
                  <div className="flex items-center justify-between">
                    <div className="flex-1">
                      <p className="text-sm uppercase tracking-wider font-semibold text-white">{pos.id}</p>
                      <p className="mt-1 text-xs text-slate-400">{pos.market} • Size: {pos.size}</p>
                    </div>
                    <div className="text-right">
                      <p className={`text-sm font-bold ${pos.pnl.startsWith('+') ? 'text-emerald-400' : 'text-rose-400'}`}>
                        {pos.pnl}
                      </p>
                      <p className={`mt-1 text-xs ${pos.change.startsWith('+') ? 'text-emerald-400' : 'text-rose-400'}`}>
                        {pos.change}
                      </p>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <div className="mt-6 p-4 rounded-xl bg-gradient-to-r from-slate-800/50 to-slate-900/50 border border-slate-700">
              <p className="text-xs uppercase tracking-wider text-slate-400">Total Unrealized P&L</p>
              <p className="mt-2 text-2xl font-bold text-emerald-400">+$11,540</p>
            </div>
          </div>

          {/* Analytics & Status */}
          <aside className="rounded-2xl border border-slate-800 bg-slate-900/60 backdrop-blur-sm p-8 shadow-xl shadow-slate-950/50">
            <div className="flex items-start justify-between mb-6">
              <div>
                <p className="text-xs uppercase tracking-[0.2em] text-slate-500">Analytics</p>
                <h3 className="mt-2 text-2xl font-bold text-white">Live Metrics</h3>
              </div>
              <span className="px-2 py-1 text-xs font-medium rounded-full bg-cyan-500/20 text-cyan-300 border border-cyan-500/30">
                LIVE
              </span>
            </div>

            <div className="space-y-4">
              <div className="p-4 rounded-xl bg-slate-950/50 border border-slate-800/50">
                <p className="text-xs uppercase tracking-wider text-slate-500">Win Rate</p>
                <p className="mt-3 text-3xl font-bold text-cyan-400">71.4%</p>
                <div className="mt-2 h-1 bg-slate-800 rounded-full overflow-hidden">
                  <div className="h-full w-8/12 bg-gradient-to-r from-cyan-500 to-cyan-400"></div>
                </div>
              </div>

              <div className="p-4 rounded-xl bg-slate-950/50 border border-slate-800/50">
                <p className="text-xs uppercase tracking-wider text-slate-500">Avg Trade Duration</p>
                <p className="mt-3 text-2xl font-bold text-violet-400">4h 23m</p>
              </div>

              <div className="p-4 rounded-xl bg-slate-950/50 border border-slate-800/50">
                <p className="text-xs uppercase tracking-wider text-slate-500">Sharpe Ratio</p>
                <p className="mt-3 text-2xl font-bold text-emerald-400">2.47</p>
              </div>

              <div className="p-4 rounded-xl bg-slate-950/50 border border-slate-800/50">
                <p className="text-xs uppercase tracking-wider text-slate-500">Max Drawdown</p>
                <p className="mt-3 text-2xl font-bold text-rose-400">-8.2%</p>
              </div>
            </div>

            <div className="mt-6 p-4 rounded-xl bg-gradient-to-br from-slate-800/30 to-slate-900/50 border border-slate-700/50">
              <p className="text-xs text-slate-400 text-center">System Status</p>
              <div className="mt-3 flex items-center justify-center gap-2">
                <div className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse"></div>
                <p className="text-sm font-semibold text-emerald-400">All Systems Optimal</p>
              </div>
            </div>
          </aside>
        </div>

        {/* Alert Zone */}
        <div className="mt-8 rounded-2xl border border-slate-800 bg-gradient-to-r from-slate-900/50 to-slate-950/50 backdrop-blur-sm p-6">
          <div className="flex items-start gap-4">
            <div className="w-10 h-10 rounded-full bg-blue-500/10 flex items-center justify-center flex-shrink-0 border border-blue-500/30">
              <svg className="w-5 h-5 text-blue-400" fill="currentColor" viewBox="0 0 20 20">
                <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7-4a1 1 0 11-2 0 1 1 0 012 0zM9 9a1 1 0 000 2v3a1 1 0 001 1h1a1 1 0 100-2v-3a1 1 0 00-1-1H9z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="flex-1">
              <p className="font-semibold text-white">Anti-Noise Filter Active</p>
              <p className="mt-1 text-sm text-slate-400">
                System is actively filtering market noise. {noiseFiltered} meaningless rumors have been blocked this session. All trade signals verified through structural event analysis.
              </p>
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800/50 bg-slate-900/30 backdrop-blur-sm mt-16 py-6">
        <div className="max-w-7xl mx-auto px-6 text-center">
          <p className="text-xs text-slate-500">
            Edrak Trading Bot © 2024 | Anti-Noise Filtered Intelligence | Simulated Trading Terminal
          </p>
        </div>
      </footer>
    </div>
  );
}

export default Dashboard;
