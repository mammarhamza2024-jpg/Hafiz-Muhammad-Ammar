"""Main: CLI entry point"""
import sys
from src.config import check_config
from src.code_gen import generate_full_project

def main():
    check_config()
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "PID line follower"
    print(f"\n🤖 Query: '{query}'")
    print("⏳ AI se code generate ho raha hai (30-60 sec)...\n")

    result = generate_full_project(query)

    if result["success"]:
        print("=" * 70)
        print(f"📦 {result['project']} ({result['id']}) — {result['board']}")
        print("=" * 70)
        print(result["full_response"])
    else:
        print(f"❌ {result['message']}")

if __name__ == "__main__":
    main()