
import sys

from user_interface import user_mode, computer_mode

USAGE = "Usage: python main.py [user | cpu | bench]"


def ask_mode():
    while True:
        print("")
        print("Sokoban")
        print("  1) Play (user mode)")
        print("  2) Watch the computer solve (computer mode)")
        print("  3) Run benchmarks")
        answer = input("Choose 1, 2 or 3: ").strip()

        if answer == "1":
            return "user"
        if answer == "2":
            return "cpu"
        if answer == "3":
            return "bench"
        print("Please type 1, 2 or 3.")


def run_benchmarks():
    try:
        from benchmarks import compare
    except ImportError:
        print("benchmarks/compare.py does not exist yet.")
        return
    compare.main()


def main():
    if len(sys.argv) > 1:
        mode = sys.argv[1]
    else:
        mode = ask_mode()

    if mode == "user":
        user_mode.main()
    elif mode == "cpu":
        computer_mode.main()
    elif mode == "bench":
        run_benchmarks()
    else:
        print(USAGE)


if __name__ == "__main__":
    main()