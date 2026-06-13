"""
Benchmark runner: runs all 6 benchmark profiles through both Sonnet (live-use model)
and Opus (validation model), and reports posture score deltas + per-category
agreement. Intended to demonstrate scoring consistency/rigor.

Usage:
    export ANTHROPIC_API_KEY=sk-ant-...
    python run_benchmark.py
    python run_benchmark.py --save results/   # also dump full JSON per profile
"""

import argparse
import json
import os
import sys
import time

from benchmark_profiles import BENCHMARK_PROFILES
from analysis_engine import analyze_agent, SONNET_MODEL, OPUS_MODEL


def category_risk_map(scores):
    return {c.code: c.risk_level for c in scores}


def compare_categories(sonnet_scores, opus_scores):
    s_map = category_risk_map(sonnet_scores)
    o_map = category_risk_map(opus_scores)
    agree, total = 0, 0
    diffs = []
    for code in s_map:
        total += 1
        if s_map[code] == o_map.get(code):
            agree += 1
        else:
            diffs.append((code, s_map[code], o_map.get(code)))
    return agree, total, diffs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--save", type=str, default=None, help="Directory to save raw JSON results")
    parser.add_argument("--only", type=str, default=None, help="Run only the profile with this agent_name substring")
    args = parser.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("ERROR: ANTHROPIC_API_KEY not set.", file=sys.stderr)
        sys.exit(1)

    if args.save:
        os.makedirs(args.save, exist_ok=True)

    profiles = BENCHMARK_PROFILES
    if args.only:
        profiles = [p for p in profiles if args.only.lower() in p.agent_name.lower()]
        if not profiles:
            print(f"No profile matches '{args.only}'")
            sys.exit(1)

    print(f"{'Agent':<40} {'Sonnet':>8} {'Opus':>8} {'Delta':>7} {'Agree (ASI+LLM)':>16}")
    print("-" * 85)

    for profile in profiles:
        sonnet_result = analyze_agent(profile, model=SONNET_MODEL)
        time.sleep(0.5)
        opus_result = analyze_agent(profile, model=OPUS_MODEL)

        delta = sonnet_result.overall_posture_score - opus_result.overall_posture_score

        agree_asi, total_asi, diffs_asi = compare_categories(
            sonnet_result.agentic_framework_scores, opus_result.agentic_framework_scores
        )
        agree_llm, total_llm, diffs_llm = compare_categories(
            sonnet_result.llm_framework_scores, opus_result.llm_framework_scores
        )

        print(
            f"{profile.agent_name:<40} "
            f"{sonnet_result.overall_posture_score:>8} "
            f"{opus_result.overall_posture_score:>8} "
            f"{delta:>+7} "
            f"{agree_asi}/{total_asi} + {agree_llm}/{total_llm}"
        )

        for code, s_level, o_level in diffs_asi + diffs_llm:
            print(f"    [diff] {code}: Sonnet={s_level!r} vs Opus={o_level!r}")

        if args.save:
            safe_name = profile.agent_name.lower().replace(" ", "_")
            with open(os.path.join(args.save, f"{safe_name}_sonnet.json"), "w") as f:
                json.dump(sonnet_result.model_dump(), f, indent=2)
            with open(os.path.join(args.save, f"{safe_name}_opus.json"), "w") as f:
                json.dump(opus_result.model_dump(), f, indent=2)

        time.sleep(0.5)

    print("\nDone.")


if __name__ == "__main__":
    main()
