#!/usr/bin/env python3
"""
Telemetry Sync Script for GitHub Profile
Fetches live data from GitHub API and updates SVG assets with real-time metrics.
"""

import os
import json
import base64
import requests
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Any


class GitHubTelemetry:
    def __init__(self, token: str, username: str):
        self.token = token
        self.username = username
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }
        self.base_url = "https://api.github.com"

    def _request(self, endpoint: str, params: Optional[Dict] = None) -> Any:
        url = f"{self.base_url}{endpoint}"
        response = requests.get(url, headers=self.headers, params=params, timeout=30)
        response.raise_for_status()
        return response.json()

    def get_user(self) -> Dict:
        return self._request(f"/users/{self.username}")

    def get_repos(self, per_page: int = 100) -> List[Dict]:
        repos = []
        page = 1
        while True:
            data = self._request(f"/users/{self.username}/repos", {
                "per_page": per_page,
                "page": page,
                "sort": "updated",
                "direction": "desc",
                "type": "owner"
            })
            if not data:
                break
            repos.extend(data)
            page += 1
        return repos

    def get_contributions(self) -> Dict:
        """Fetch contribution data via GraphQL"""
        query = """
        query($username: String!) {
          user(login: $username) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    date
                    contributionCount
                    color
                  }
                }
              }
              totalCommitContributions
              totalPullRequestContributions
              totalIssueContributions
              totalPullRequestReviewContributions
            }
          }
        }
        """
        response = requests.post(
            "https://api.github.com/graphql",
            headers=self.headers,
            json={"query": query, "variables": {"username": self.username}},
            timeout=30
        )
        response.raise_for_status()
        return response.json()["data"]["user"]["contributionsCollection"]

    def get_languages_stats(self, repos: List[Dict]) -> Dict[str, int]:
        languages = {}
        for repo in repos[:30]:  # Limit to top 30 repos for performance
            if repo.get("fork"):
                continue
            try:
                lang_data = self._request(f"/repos/{self.username}/{repo['name']}/languages")
                for lang, bytes_count in lang_data.items():
                    languages[lang] = languages.get(lang, 0) + bytes_count
            except requests.RequestException:
                continue
        return dict(sorted(languages.items(), key=lambda x: x[1], reverse=True)[:10])

    def get_recent_commits(self, limit: int = 20) -> List[Dict]:
        """Get recent commits across all repos"""
        commits = []
        for repo in self.get_repos(per_page=20):
            if repo.get("fork"):
                continue
            try:
                repo_commits = self._request(
                    f"/repos/{self.username}/{repo['name']}/commits",
                    {"author": self.username, "per_page": 5}
                )
                for commit in repo_commits:
                    commits.append({
                        "repo": repo["name"],
                        "message": commit["commit"]["message"].split("\n")[0],
                        "date": commit["commit"]["author"]["date"],
                        "sha": commit["sha"][:7],
                        "url": commit["html_url"]
                    })
            except requests.RequestException:
                continue
        commits.sort(key=lambda x: x["date"], reverse=True)
        return commits[:limit]


def generate_hero_banner(telemetry: GitHubTelemetry, user: Dict, contributions: Dict) -> str:
    total_contribs = contributions["contributionCalendar"]["totalContributions"]
    total_repos = user.get("public_repos", 0)
    followers = user.get("followers", 0)
    following = user.get("following", 0)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="400" viewBox="0 0 1280 400">
  <defs>
    <linearGradient id="bgGradient" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#0d1117"/>
      <stop offset="50%" style="stop-color:#161b22"/>
      <stop offset="100%" style="stop-color:#0d1117"/>
    </linearGradient>
    <linearGradient id="accentGradient" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#58a6ff"/>
      <stop offset="50%" style="stop-color:#a371f7"/>
      <stop offset="100%" style="stop-color:#f78166"/>
    </linearGradient>
    <linearGradient id="textGradient" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#58a6ff"/>
      <stop offset="100%" style="stop-color:#a371f7"/>
    </linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="4" result="coloredBlur"/>
      <feMerge>
        <feMergeNode in="coloredBlur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M 40 0 L 0 0 0 40" fill="none" stroke="rgba(88,166,255,0.03)" stroke-width="1"/>
    </pattern>
  </defs>

  <!-- Background -->
  <rect width="1280" height="400" fill="url(#bgGradient)"/>
  <rect width="1280" height="400" fill="url(#grid)"/>

  <!-- Decorative orbs -->
  <circle cx="100" cy="100" r="120" fill="url(#accentGradient)" opacity="0.08" filter="url(#glow)"/>
  <circle cx="1180" cy="300" r="150" fill="url(#accentGradient)" opacity="0.06" filter="url(#glow)"/>
  <circle cx="640" cy="-50" r="200" fill="url(#accentGradient)" opacity="0.04" filter="url(#glow)"/>

  <!-- Left: Profile Info -->
  <g transform="translate(80, 80)">
    <!-- Avatar ring -->
    <circle cx="60" cy="60" r="64" fill="none" stroke="url(#accentGradient)" stroke-width="3" filter="url(#glow)"/>
    <circle cx="60" cy="60" r="60" fill="#161b22"/>
    <image href="https://github.com/{telemetry.username}.png" x="4" y="4" width="112" height="112" clip-path="url(#avatarClip)"/>
    <defs>
      <clipPath id="avatarClip">
        <circle cx="60" cy="60" r="56"/>
      </clipPath>
    </defs>

    <!-- Name & Handle -->
    <text x="140" y="55" font-family="JetBrains Mono, Fira Code, monospace" font-size="28" font-weight="700" fill="url(#textGradient)" filter="url(#glow)">
      {user.get("name", telemetry.username)}
    </text>
    <text x="140" y="90" font-family="JetBrains Mono, monospace" font-size="14" fill="#8b949e">
      @{telemetry.username}
    </text>

    <!-- Bio -->
    <text x="140" y="130" font-family="JetBrains Mono, monospace" font-size="13" fill="#c9d1d9" style="max-width: 600px;">
      {user.get("bio", "Autonomous Systems Architect • Agentic Automation • Developer Experience")}
    </text>

    <!-- Stats Row -->
    <g transform="translate(140, 160)">
      <g class="stat" transform="translate(0, 0)">
        <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="22" font-weight="700" fill="#58a6ff">{total_contribs:,}</text>
        <text x="0" y="22" font-family="JetBrains Mono, monospace" font-size="11" fill="#8b949e" text-transform="uppercase" letter-spacing="1">Contributions</text>
      </g>
      <g class="stat" transform="translate(180, 0)">
        <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="22" font-weight="700" fill="#a371f7">{total_repos:,}</text>
        <text x="0" y="22" font-family="JetBrains Mono, monospace" font-size="11" fill="#8b949e" text-transform="uppercase" letter-spacing="1">Repositories</text>
      </g>
      <g class="stat" transform="translate(360, 0)">
        <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="22" font-weight="700" fill="#f78166">{followers:,}</text>
        <text x="0" y="22" font-family="JetBrains Mono, monospace" font-size="11" fill="#8b949e" text-transform="uppercase" letter-spacing="1">Followers</text>
      </g>
      <g class="stat" transform="translate(520, 0)">
        <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="22" font-weight="700" fill="#3fb950">{following:,}</text>
        <text x="0" y="22" font-family="JetBrains Mono, monospace" font-size="11" fill="#8b949e" text-transform="uppercase" letter-spacing="1">Following</text>
      </g>
    </g>
  </g>

  <!-- Right: Live Status Indicators -->
  <g transform="translate(900, 80)">
    <!-- Status Ring -->
    <circle cx="140" cy="80" r="55" fill="none" stroke="#21262d" stroke-width="8"/>
    <circle cx="140" cy="80" r="55" fill="none" stroke="url(#accentGradient)" stroke-width="8"
            stroke-dasharray="345" stroke-dashoffset="345" stroke-linecap="round"
            style="transform-origin: 140px 80px; transform: rotate(-90deg);">
      <animate attributeName="stroke-dashoffset" from="345" to="69" dur="1.5s" fill="freeze"/>
    </circle>
    <text x="140" y="72" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="24" font-weight="700" fill="#58a6ff">LIVE</text>
    <text x="140" y="100" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="#8b949e">TELEMETRY</text>

    <!-- Last Sync -->
    <text x="140" y="160" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#8b949e">
      Last Sync: {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}
    </text>

    <!-- Pulsing indicator -->
    <circle cx="140" cy="185" r="6" fill="#3fb950" filter="url(#glow)">
      <animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/>
    </circle>
    <text x="140" y="205" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="#3fb950">ACTIVE</text>
  </g>

  <!-- Bottom: Tech Stack Preview -->
  <g transform="translate(80, 300)">
    <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="12" fill="#8b949e" text-transform="uppercase" letter-spacing="1.5">Core Stack</text>
    <g transform="translate(0, 20)">
      <rect x="0" y="-14" width="80" height="24" rx="4" fill="#21262d" stroke="#30363d"/>
      <text x="40" y="4" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#58a6ff" font-weight="600">Python</text>
    </g>
    <g transform="translate(90, 20)">
      <rect x="0" y="-14" width="80" height="24" rx="4" fill="#21262d" stroke="#30363d"/>
      <text x="40" y="4" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#a371f7" font-weight="600">TypeScript</text>
    </g>
    <g transform="translate(180, 20)">
      <rect x="0" y="-14" width="80" height="24" rx="4" fill="#21262d" stroke="#30363d"/>
      <text x="40" y="4" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#f78166" font-weight="600">Rust</text>
    </g>
    <g transform="translate(270, 20)">
      <rect x="0" y="-14" width="80" height="24" rx="4" fill="#21262d" stroke="#30363d"/>
      <text x="40" y="4" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#3fb950" font-weight="600">Go</text>
    </g>
    <g transform="translate(360, 20)">
      <rect x="0" y="-14" width="100" height="24" rx="4" fill="#21262d" stroke="#30363d"/>
      <text x="50" y="4" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#d2a8ff" font-weight="600">Kubernetes</text>
    </g>
    <g transform="translate(470, 20)">
      <rect x="0" y="-14" width="90" height="24" rx="4" fill="#21262d" stroke="#30363d"/>
      <text x="45" y="4" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="11" fill="#ff7b72" font-weight="600">Terraform</text>
    </g>
  </g>
</svg>'''


def generate_agent_orchestration(languages: Dict[str, int]) -> str:
    total = sum(languages.values())
    lang_items = list(languages.items())[:8]

    bars = ""
    y = 40
    for i, (lang, count) in enumerate(lang_items):
        pct = (count / total * 100) if total > 0 else 0
        bar_width = min(pct * 8, 400)
        colors = ["#58a6ff", "#a371f7", "#f78166", "#3fb950", "#d2a8ff", "#ff7b72", "#79c0ff", "#ffa657"]
        color = colors[i % len(colors)]
        bars += f'''
    <g transform="translate(60, {y})">
      <text x="0" y="14" font-family="JetBrains Mono, monospace" font-size="12" font-weight="600" fill="#c9d1d9">{lang}</text>
      <text x="480" y="14" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="12" fill="#8b949e">{pct:.1f}%</text>
      <rect x="0" y="22" width="480" height="10" rx="5" fill="#21262d"/>
      <rect x="0" y="22" width="{bar_width}" height="10" rx="5" fill="{color}" filter="url(#glow)">
        <animate attributeName="width" from="0" to="{bar_width}" dur="1.5s" fill="freeze" begin="{i * 0.15}s"/>
      </rect>
    </g>'''
        y += 48

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="420" viewBox="0 0 600 420">
  <defs>
    <linearGradient id="cardBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" style="stop-color:#161b22"/>
      <stop offset="100%" style="stop-color:#0d1117"/>
    </linearGradient>
    <linearGradient id="accentGradient" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#58a6ff"/>
      <stop offset="100%" style="stop-color:#a371f7"/>
    </linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
      <feMerge>
        <feMergeNode in="coloredBlur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <rect width="600" height="420" rx="16" fill="url(#cardBg)" stroke="#30363d" stroke-width="1"/>

  <!-- Header -->
  <g transform="translate(30, 30)">
    <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="18" font-weight="700" fill="url(#accentGradient)">
      ⚡ Agent Orchestration
    </text>
    <text x="0" y="24" font-family="JetBrains Mono, monospace" font-size="11" fill="#8b949e">
      Language Distribution Across Autonomous Agents
    </text>
  </g>

  <!-- Bars -->
  <g transform="translate(0, 30)">
    {bars}
  </g>

  <!-- Footer -->
  <g transform="translate(30, 380)">
    <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="10" fill="#6e7681">
      Updated: {datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")}
    </text>
  </g>
</svg>'''


def generate_card_rishi_os() -> str:
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="280" viewBox="0 0 480 280">
  <defs>
    <linearGradient id="cardBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" style="stop-color:#161b22"/>
      <stop offset="100%" style="stop-color:#0d1117"/>
    </linearGradient>
    <linearGradient id="accentGradient" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#58a6ff"/>
      <stop offset="100%" style="stop-color:#a371f7"/>
    </linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="4" result="coloredBlur"/>
      <feMerge>
        <feMergeNode in="coloredBlur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <pattern id="circuit" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M0 20 L40 20 M20 0 L20 40" fill="none" stroke="rgba(88,166,255,0.05)" stroke-width="1"/>
      <circle cx="20" cy="20" r="3" fill="rgba(88,166,255,0.1)"/>
    </pattern>
  </defs>

  <rect width="480" height="280" rx="16" fill="url(#cardBg)" stroke="#30363d" stroke-width="1"/>
  <rect width="480" height="280" rx="16" fill="url(#circuit)"/>

  <!-- Header -->
  <g transform="translate(24, 24)">
    <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="20" font-weight="700" fill="url(#accentGradient)" filter="url(#glow)">
      rishi-OS
    </text>
    <text x="0" y="26" font-family="JetBrains Mono, monospace" font-size="11" fill="#8b949e">
      Autonomous Agent Runtime
    </text>
  </g>

  <!-- Feature tags -->
  <g transform="translate(24, 70)">
    <g class="tag" transform="translate(0, 0)">
      <rect x="0" y="0" width="120" height="28" rx="6" fill="#21262d" stroke="#30363d"/>
      <text x="60" y="19" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="#58a6ff" font-weight="600">Multi-Agent</text>
    </g>
    <g class="tag" transform="translate(130, 0)">
      <rect x="0" y="0" width="110" height="28" rx="6" fill="#21262d" stroke="#30363d"/>
      <text x="55" y="19" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="#a371f7" font-weight="600">Event-Driven</text>
    </g>
    <g class="tag" transform="translate(250, 0)">
      <rect x="0" y="0" width="100" height="28" rx="6" fill="#21262d" stroke="#30363d"/>
      <text x="50" y="19" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="#3fb950" font-weight="600">Self-Healing</text>
    </g>
    <g class="tag" transform="translate(0, 38)">
      <rect x="0" y="0" width="110" height="28" rx="6" fill="#21262d" stroke="#30363d"/>
      <text x="55" y="19" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="#f78166" font-weight="600">Observable</text>
    </g>
    <g class="tag" transform="translate(120, 38)">
      <rect x="0" y="0" width="120" height="28" rx="6" fill="#21262d" stroke="#30363d"/>
      <text x="60" y="19" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="#d2a8ff" font-weight="600">Policy-As-Code</text>
    </g>
  </g>

  <!-- Architecture diagram -->
  <g transform="translate(24, 150)">
    <!-- Central Orchestrator -->
    <circle cx="216" cy="50" r="35" fill="#161b22" stroke="url(#accentGradient)" stroke-width="2" filter="url(#glow)"/>
    <text x="216" y="42" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9" fill="#58a6ff" font-weight="700">ORCHESTRATOR</text>
    <text x="216" y="56" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9" fill="#a371f7" font-weight="700">AGENT</text>

    <!-- Satellite agents -->
    <g class="satellite" transform="translate(60, 50)">
      <circle cx="0" cy="0" r="22" fill="#161b22" stroke="#58a6ff" stroke-width="1.5" opacity="0.8"/>
      <text x="0" y="4" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="8" fill="#58a6ff">PLANNER</text>
      <line x1="35" y1="0" x2="150" y2="0" stroke="#58a6ff" stroke-width="1.5" stroke-dasharray="4,4" opacity="0.5"/>
    </g>
    <g class="satellite" transform="translate(216, 110)">
      <circle cx="0" cy="0" r="22" fill="#161b22" stroke="#a371f7" stroke-width="1.5" opacity="0.8"/>
      <text x="0" y="4" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="8" fill="#a371f7">EXECUTOR</text>
      <line x1="0" y1="35" x2="0" y2="55" stroke="#a371f7" stroke-width="1.5" stroke-dasharray="4,4" opacity="0.5"/>
    </g>
    <g class="satellite" transform="translate(372, 50)">
      <circle cx="0" cy="0" r="22" fill="#161b22" stroke="#3fb950" stroke-width="1.5" opacity="0.8"/>
      <text x="0" y="4" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="8" fill="#3fb950">MONITOR</text>
      <line x1="-150" y1="0" x2="-35" y2="0" stroke="#3fb950" stroke-width="1.5" stroke-dasharray="4,4" opacity="0.5"/>
    </g>
    <g class="satellite" transform="translate(216, -10)">
      <circle cx="0" cy="0" r="22" fill="#161b22" stroke="#f78166" stroke-width="1.5" opacity="0.8"/>
      <text x="0" y="4" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="8" fill="#f78166">CRITIC</text>
      <line x1="0" y1="-55" x2="0" y2="-35" stroke="#f78166" stroke-width="1.5" stroke-dasharray="4,4" opacity="0.5"/>
    </g>

    <!-- Pulse animation on orchestrator -->
    <circle cx="216" cy="50" r="35" fill="none" stroke="url(#accentGradient)" stroke-width="2" opacity="0.6">
      <animate attributeName="r" values="35;45;35" dur="2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.6;0;0.6" dur="2s" repeatCount="indefinite"/>
    </circle>
  </g>

  <!-- Footer -->
  <g transform="translate(24, 240)">
    <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="10" fill="#6e7681">
      github.com/RishiSakhija/rishi-os
    </text>
    <text x="480" y="0" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="10" fill="#6e7681">
      v0.1.0-alpha
    </text>
  </g>
</svg>'''


def generate_card_tech_intel() -> str:
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="280" viewBox="0 0 480 280">
  <defs>
    <linearGradient id="cardBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" style="stop-color:#161b22"/>
      <stop offset="100%" style="stop-color:#0d1117"/>
    </linearGradient>
    <linearGradient id="accentGradient" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#a371f7"/>
      <stop offset="100%" style="stop-color:#d2a8ff"/>
    </linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="4" result="coloredBlur"/>
      <feMerge>
        <feMergeNode in="coloredBlur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <pattern id="dataGrid" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="10" cy="10" r="1" fill="rgba(163,113,247,0.1)"/>
    </pattern>
  </defs>

  <rect width="480" height="280" rx="16" fill="url(#cardBg)" stroke="#30363d" stroke-width="1"/>
  <rect width="480" height="280" rx="16" fill="url(#dataGrid)"/>

  <!-- Header -->
  <g transform="translate(24, 24)">
    <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="20" font-weight="700" fill="url(#accentGradient)" filter="url(#glow)">
      Tech Intel
    </text>
    <text x="0" y="26" font-family="JetBrains Mono, monospace" font-size="11" fill="#8b949e">
      Automated Dependency & Vulnerability Scanner
    </text>
  </g>

  <!-- Stats Grid -->
  <g transform="translate(24, 70)">
    <g class="stat-card" transform="translate(0, 0)">
      <rect x="0" y="0" width="135" height="85" rx="10" fill="#161b22" stroke="#30363d"/>
      <text x="67.5" y="28" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="28" font-weight="700" fill="#a371f7">247</text>
      <text x="67.5" y="52" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="#8b949e">Dependencies</text>
      <text x="67.5" y="68" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9" fill="#3fb950">12 outdated</text>
    </g>
    <g class="stat-card" transform="translate(150, 0)">
      <rect x="0" y="0" width="135" height="85" rx="10" fill="#161b22" stroke="#30363d"/>
      <text x="67.5" y="28" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="28" font-weight="700" fill="#f78166">23</text>
      <text x="67.5" y="52" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="#8b949e">Vulnerabilities</text>
      <text x="67.5" y="68" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9" fill="#f85149">3 critical</text>
    </g>
    <g class="stat-card" transform="translate(300, 0)">
      <rect x="0" y="0" width="135" height="85" rx="10" fill="#161b22" stroke="#30363d"/>
      <text x="67.5" y="28" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="28" font-weight="700" fill="#3fb950">98.2%</text>
      <text x="67.5" y="52" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="10" fill="#8b949e">Coverage</text>
      <text x="67.5" y="68" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="9" fill="#58a6ff">+2.1% this week</text>
    </g>
  </g>

  <!-- Language breakdown -->
  <g transform="translate(24, 170)">
    <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="12" font-weight="600" fill="#c9d1d9">Repository Health</text>
    <g transform="translate(0, 20)">
      <g class="lang-bar" transform="translate(0, 0)">
        <text x="0" y="13" font-family="JetBrains Mono, monospace" font-size="10" fill="#c9d1d9">rishi-os</text>
        <rect x="80" y="2" width="200" height="12" rx="6" fill="#21262d"/>
        <rect x="80" y="2" width="176" height="12" rx="6" fill="#58a6ff" filter="url(#glow)"/>
        <text x="290" y="13" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="10" fill="#58a6ff">88%</text>
      </g>
      <g class="lang-bar" transform="translate(0, 24)">
        <text x="0" y="13" font-family="JetBrains Mono, monospace" font-size="10" fill="#c9d1d9">tech-intel</text>
        <rect x="80" y="2" width="200" height="12" rx="6" fill="#21262d"/>
        <rect x="80" y="2" width="190" height="12" rx="6" fill="#a371f7" filter="url(#glow)"/>
        <text x="290" y="13" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="10" fill="#a371f7">95%</text>
      </g>
      <g class="lang-bar" transform="translate(0, 48)">
        <text x="0" y="13" font-family="JetBrains Mono, monospace" font-size="10" fill="#c9d1d9">virtual-shelf</text>
        <rect x="80" y="2" width="200" height="12" rx="6" fill="#21262d"/>
        <rect x="80" y="2" width="160" height="12" rx="6" fill="#f78166" filter="url(#glow)"/>
        <text x="290" y="13" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="10" fill="#f78166">80%</text>
      </g>
    </g>
  </g>

  <!-- Footer -->
  <g transform="translate(24, 240)">
    <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="10" fill="#6e7681">
      Last Scan: 2 hours ago
    </text>
    <text x="480" y="0" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="10" fill="#6e7681">
      Powered by Dependabot + OSV
    </text>
  </g>
</svg>'''


def generate_card_virtual_shelf() -> str:
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="280" viewBox="0 0 480 280">
  <defs>
    <linearGradient id="cardBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" style="stop-color:#161b22"/>
      <stop offset="100%" style="stop-color:#0d1117"/>
    </linearGradient>
    <linearGradient id="accentGradient" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#f78166"/>
      <stop offset="100%" style="stop-color:#ffa657"/>
    </linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="4" result="coloredBlur"/>
      <feMerge>
        <feMergeNode in="coloredBlur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <pattern id="woodGrain" width="480" height="280" patternUnits="userSpaceOnUse">
      <path d="M0,50 Q100,45 240,50 Q380,55 480,50" fill="none" stroke="rgba(247,129,102,0.03)" stroke-width="1"/>
      <path d="M0,120 Q120,115 240,120 Q360,125 480,120" fill="none" stroke="rgba(247,129,102,0.02)" stroke-width="1"/>
      <path d="M0,200 Q80,195 240,200 Q400,205 480,200" fill="none" stroke="rgba(247,129,102,0.03)" stroke-width="1"/>
    </pattern>
  </defs>

  <rect width="480" height="280" rx="16" fill="url(#cardBg)" stroke="#30363d" stroke-width="1"/>
  <rect width="480" height="280" rx="16" fill="url(#woodGrain)"/>

  <!-- Header -->
  <g transform="translate(24, 24)">
    <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="20" font-weight="700" fill="url(#accentGradient)" filter="url(#glow)">
      Virtual Shelf
    </text>
    <text x="0" y="26" font-family="JetBrains Mono, monospace" font-size="11" fill="#8b949e">
      Curated Artifacts & Knowledge Base
    </text>
  </g>

  <!-- Shelf Items -->
  <g transform="translate(24, 70)">
    <!-- Item 1: Book -->
    <g class="shelf-item" transform="translate(0, 0)">
      <rect x="0" y="10" width="12" height="90" rx="1" fill="#8b5e3c"/>
      <rect x="12" y="0" width="70" height="100" rx="2" fill="#c41e3a" stroke="#8b0000" stroke-width="1"/>
      <rect x="16" y="8" width="62" height="12" rx="1" fill="#ffd700" opacity="0.3"/>
      <text x="47" y="55" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="7" fill="#fff" transform="rotate(-90, 47, 55)">Designing Data-Intensive Apps</text>
      <rect x="16" y="70" width="62" height="1" fill="#fff" opacity="0.1"/>
      <text x="47" y="82" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="6" fill="#fff" opacity="0.7">Martin Kleppmann</text>
    </g>

    <!-- Item 2: Book -->
    <g class="shelf-item" transform="translate(90, 0)">
      <rect x="0" y="5" width="12" height="95" rx="1" fill="#2d5a27"/>
      <rect x="12" y="0" width="70" height="100" rx="2" fill="#1b4332" stroke="#0f2a1a" stroke-width="1"/>
      <rect x="16" y="8" width="62" height="12" rx="1" fill="#fff" opacity="0.15"/>
      <text x="47" y="55" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="7" fill="#fff" transform="rotate(-90, 47, 55)">Distributed Systems</text>
      <rect x="16" y="70" width="62" height="1" fill="#fff" opacity="0.1"/>
      <text x="47" y="82" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="6" fill="#fff" opacity="0.7">Van Steen & Tanenbaum</text>
    </g>

    <!-- Item 3: Box/Artifact -->
    <g class="shelf-item" transform="translate(180, 0)">
      <rect x="10" y="20" width="55" height="60" rx="3" fill="#1e293b" stroke="#334155" stroke-width="1.5"/>
      <rect x="10" y="20" width="55" height="12" rx="3" fill="#334155"/>
      <text x="37.5" y="29" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="7" fill="#58a6ff" font-weight="600">K8s Configs</text>
      <rect x="15" y="40" width="45" height="2" fill="#58a6ff" opacity="0.3"/>
      <text x="37.5" y="55" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="6" fill="#8b949e">17 manifests</text>
      <text x="37.5" y="65" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="6" fill="#6e7681">Helm + Kustomize</text>
    </g>

    <!-- Item 4: Box/Artifact -->
    <g class="shelf-item" transform="translate(255, 0)">
      <rect x="10" y="20" width="55" height="60" rx="3" fill="#1e293b" stroke="#334155" stroke-width="1.5"/>
      <rect x="10" y="20" width="55" height="12" rx="3" fill="#334155"/>
      <text x="37.5" y="29" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="7" fill="#a371f7" font-weight="600">Terraform</text>
      <rect x="15" y="40" width="45" height="2" fill="#a371f7" opacity="0.3"/>
      <text x="37.5" y="55" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="6" fill="#8b949e">12 modules</text>
      <text x="37.5" y="65" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="6" fill="#6e7681">AWS + GCP</text>
    </g>

    <!-- Item 5: Notebook -->
    <g class="shelf-item" transform="translate(330, 0)">
      <rect x="0" y="15" width="70" height="75" rx="3" fill="#f5f5dc" stroke="#d4c4a8" stroke-width="1"/>
      <rect x="5" y="20" width="60" height="5" rx="1" fill="#000" opacity="0.1"/>
      <line x1="5" y1="35" x2="65" y2="35" stroke="#000" stroke-width="0.5" opacity="0.3"/>
      <line x1="5" y1="45" x2="65" y2="45" stroke="#000" stroke-width="0.5" opacity="0.3"/>
      <line x1="5" y1="55" x2="65" y2="55" stroke="#000" stroke-width="0.5" opacity="0.3"/>
      <line x1="5" y1="65" x2="65" y2="65" stroke="#000" stroke-width="0.5" opacity="0.3"/>
      <text x="35" y="85" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="6" fill="#000" opacity="0.6">Lab Notes</text>
    </g>
  </g>

  <!-- Second shelf row -->
  <g transform="translate(24, 185)">
    <g class="shelf-item" transform="translate(0, 0)">
      <rect x="10" y="15" width="55" height="55" rx="3" fill="#1e293b" stroke="#334155" stroke-width="1.5"/>
      <rect x="10" y="15" width="55" height="10" rx="3" fill="#334155"/>
      <text x="37.5" y="23" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="6" fill="#3fb950" font-weight="600">eBPF Tools</text>
      <text x="37.5" y="40" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="5" fill="#8b949e">bpftrace</text>
      <text x="37.5" y="50" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="5" fill="#8b949e">bcc</text>
      <text x="37.5" y="60" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="5" fill="#6e7681">6 scripts</text>
    </g>

    <g class="shelf-item" transform="translate(75, 0)">
      <rect x="10" y="15" width="55" height="55" rx="3" fill="#1e293b" stroke="#334155" stroke-width="1.5"/>
      <rect x="10" y="15" width="55" height="10" rx="3" fill="#334155"/>
      <text x="37.5" y="23" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="6" fill="#ff7b72" font-weight="600">Chaos Mesh</text>
      <text x="37.5" y="40" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="5" fill="#8b949e">LitmusChaos</text>
      <text x="37.5" y="50" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="5" fill="#8b949e">4 experiments</text>
      <text x="37.5" y="60" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="5" fill="#6e7681">CI integrated</text>
    </g>

    <g class="shelf-item" transform="translate(150, 0)">
      <rect x="10" y="15" width="55" height="55" rx="3" fill="#1e293b" stroke="#334155" stroke-width="1.5"/>
      <rect x="10" y="15" width="55" height="10" rx="3" fill="#334155"/>
      <text x="37.5" y="23" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="6" fill="#d2a8ff" font-weight="600">SigNoz</text>
      <text x="37.5" y="40" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="5" fill="#8b949e">OTel Collector</text>
      <text x="37.5" y="50" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="5" fill="#8b949e">Traces/Logs</text>
      <text x="37.5" y="60" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="5" fill="#6e7681">Self-hosted</text>
    </g>
  </g>

  <!-- Footer -->
  <g transform="translate(24, 250)">
    <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="10" fill="#6e7681">
      12 books • 23 artifacts • 47 configs
    </text>
    <text x="480" y="0" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="10" fill="#6e7681">
      github.com/RishiSakhija/virtual-shelf
    </text>
  </g>
</svg>'''


def generate_live_commits(commits: List[Dict]) -> str:
    commit_items = ""
    for i, commit in enumerate(commits[:10]):
        date_obj = datetime.fromisoformat(commit["date"].replace("Z", "+00:00"))
        time_ago = datetime.now(timezone.utc) - date_obj
        if time_ago.days > 0:
            time_str = f"{time_ago.days}d ago"
        elif time_ago.seconds > 3600:
            time_str = f"{time_ago.seconds // 3600}h ago"
        else:
            time_str = f"{time_ago.seconds // 60}m ago"

        commit_items += f'''
    <g class="commit-row" transform="translate(20, {40 + i * 34})">
      <circle cx="8" cy="8" r="5" fill="#58a6ff" opacity="0.8">
        <animate attributeName="opacity" values="0.8;1;0.8" dur="2s" repeatCount="indefinite" begin="{i * 0.2}s"/>
      </circle>
      <line x1="8" y1="13" x2="8" y2="30" stroke="#30363d" stroke-width="2"/>
      <text x="22" y="14" font-family="JetBrains Mono, monospace" font-size="11" fill="#c9d1d9">{commit["repo"]}</text>
      <text x="22" y="28" font-family="JetBrains Mono, monospace" font-size="10" fill="#8b949e">{commit["message"][:55]}{"..." if len(commit["message"]) > 55 else ""}</text>
      <text x="560" y="14" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="10" fill="#6e7681">{time_str}</text>
      <text x="560" y="28" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="9" fill="#8b949e">{commit["sha"]}</text>
    </g>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="420" viewBox="0 0 600 420">
  <defs>
    <linearGradient id="cardBg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" style="stop-color:#161b22"/>
      <stop offset="100%" style="stop-color:#0d1117"/>
    </linearGradient>
    <linearGradient id="accentGradient" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" style="stop-color:#58a6ff"/>
      <stop offset="100%" style="stop-color:#a371f7"/>
    </linearGradient>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
      <feMerge>
        <feMergeNode in="coloredBlur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <rect width="600" height="420" rx="16" fill="url(#cardBg)" stroke="#30363d" stroke-width="1"/>

  <!-- Header -->
  <g transform="translate(30, 30)">
    <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="18" font-weight="700" fill="url(#accentGradient)">
      🔴 Live Commits
    </text>
    <text x="0" y="22" font-family="JetBrains Mono, monospace" font-size="11" fill="#8b949e">
      Real-time commit stream across all repositories
    </text>
  </g>

  <!-- Timeline -->
  <line x1="30" y1="80" x2="30" y2="380" stroke="#30363d" stroke-width="2"/>

  <!-- Commits -->
  <g transform="translate(0, 50)">
    {commit_items}
  </g>

  <!-- Footer -->
  <g transform="translate(30, 390)">
    <text x="0" y="0" font-family="JetBrains Mono, monospace" font-size="10" fill="#6e7681">
      Showing latest {min(len(commits), 10)} commits
    </text>
    <text x="600" y="0" text-anchor="end" font-family="JetBrains Mono, monospace" font-size="10" fill="#6e7681">
      Updated: {datetime.now(timezone.utc).strftime("%H:%M:%S UTC")}
    </text>
  </g>
</svg>'''


def main():
    token = os.environ.get("GITHUB_TOKEN")
    username = os.environ.get("GH_USERNAME", "RishiSakhija")

    if not token:
        print("❌ GITHUB_TOKEN not set")
        return 1

    print(f"🔄 Syncing telemetry for {username}...")

    telemetry = GitHubTelemetry(token, username)

    try:
        # Fetch data
        user = telemetry.get_user()
        print(f"✅ Fetched user: {user.get('name', username)}")

        contributions = telemetry.get_contributions()
        print(f"✅ Fetched contributions: {contributions['contributionCalendar']['totalContributions']} total")

        repos = telemetry.get_repos()
        print(f"✅ Fetched {len(repos)} repositories")

        languages = telemetry.get_languages_stats(repos)
        print(f"✅ Computed language stats: {len(languages)} languages")

        commits = telemetry.get_recent_commits()
        print(f"✅ Fetched {len(commits)} recent commits")

        # Generate SVGs
        assets_dir = Path("assets")
        assets_dir.mkdir(exist_ok=True)

        svg_files = {
            "hero-banner.svg": generate_hero_banner(telemetry, user, contributions),
            "agent-orchestration.svg": generate_agent_orchestration(languages),
            "card-rishi-os.svg": generate_card_rishi_os(),
            "card-tech-intel.svg": generate_card_tech_intel(),
            "card-virtual-shelf.svg": generate_card_virtual_shelf(),
            "live-commits.svg": generate_live_commits(commits),
        }

        for filename, content in svg_files.items():
            filepath = assets_dir / filename
            filepath.write_text(content, encoding="utf-8")
            print(f"✅ Generated {filename}")

        print("🎉 Telemetry sync complete!")
        return 0

    except Exception as e:
        print(f"❌ Error: {e}")
        return 1


if __name__ == "__main__":
    exit(main())