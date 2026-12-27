"""Reproduce las 34 referencias sin ejecutar ninguna MTU."""
from . import witnesses


def main():
    rows = witnesses()
    print("id\tstates\tline\tsteps\tones")
    for tag, r in rows.items():
        print(tag, r["states"], r["line"], r["steps"], r["ones"], sep="\t")
    print("TOTAL", len(rows), "-", sum(r["steps"] for r in rows.values()),
          sum(r["ones"] for r in rows.values()), sep="\t")


if __name__ == "__main__":
    main()
