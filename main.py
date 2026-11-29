#!/usr/bin/env python3
"""Bhatia Print Shop Cost Calculator CLI."""

from __future__ import annotations

import argparse
import sys
from urllib.parse import quote

PRICING = {
    "normal": {"bw": 4, "color": 7, "label": "Normal Document"},
    "assignment": {"bw": 3, "color": 5, "label": "Assignment / Academic Notes"},
}
BINDING_BASE = 25
FREE_BINDING_MIN_PAGES = 51
UPI_ID = "bhatiajaspreet161@oksbi"


def parse_color_pages(spec: str) -> int:
    """Parse comma-separated pages and ranges (e.g. '1, 3-5') into a page count."""
    if not spec.strip():
        return 0
    count = 0
    for raw_part in spec.split(","):
        part = raw_part.strip()
        if not part:
            continue
        if "-" in part:
            start_s, end_s = part.split("-", 1)
            start, end = int(start_s.strip()), int(end_s.strip())
            if start > end or start < 1:
                raise ValueError(f"Invalid page range: '{part}'")
            count += end - start + 1
        else:
            page = int(part)
            if page < 1:
                raise ValueError(f"Invalid page number: '{part}'")
            count += 1
    return count


def calculate_quote(
    name: str,
    category: str,
    total_pages: int,
    print_type: str,
    color_spec: str = "",
    sides: str = "single",
    copies: int = 1,
    binding: bool = False,
) -> dict[str, object]:
    """Calculate itemized printing quote matching the Bhatia Print Shop pricing rules."""
    if total_pages < 1:
        raise ValueError("Total pages must be at least 1.")
    if copies < 1:
        raise ValueError("Copies must be at least 1.")

    if print_type == "bw":
        bw_pages, color_pages = total_pages, 0
    elif print_type == "color":
        bw_pages, color_pages = 0, total_pages
    elif print_type == "mixed":
        color_pages = parse_color_pages(color_spec)
        if color_pages > total_pages:
            raise ValueError(f"Color pages ({color_pages}) exceed total pages ({total_pages}).")
        bw_pages = total_pages - color_pages
    else:
        raise ValueError(f"Unsupported print type: {print_type}")

    rates = PRICING[category]
    bw_cost = bw_pages * rates["bw"]
    color_cost = color_pages * rates["color"]
    binding_cost = (0 if total_pages >= FREE_BINDING_MIN_PAGES else BINDING_BASE) if binding else 0
    per_book = bw_cost + color_cost + binding_cost
    grand_total = per_book * copies

    return {
        "name": name,
        "category_label": rates["label"],
        "total_pages": total_pages,
        "bw_pages": bw_pages,
        "bw_rate": rates["bw"],
        "bw_cost": bw_cost,
        "color_pages": color_pages,
        "color_rate": rates["color"],
        "color_cost": color_cost,
        "sides": "Double Side (Front & Back)" if sides == "double" else "Single Side",
        "copies": copies,
        "binding": binding,
        "binding_cost": binding_cost,
        "grand_total": grand_total,
    }


def print_receipt(q: dict[str, object]) -> None:
    binding_label = (
        "FREE (>50 pages)" if q["binding"] and q["binding_cost"] == 0
        else (f"Rs.{q['binding_cost']}" if q["binding"] else "None")
    )
    print("\n=== BHATIA PRINT SHOP QUOTE ===")
    print(f"Customer       : {q['name']}")
    print(f"Category       : {q['category_label']}")
    print(f"Print Sides    : {q['sides']}")
    print(f"B&W Pages      : {q['bw_pages']} x Rs.{q['bw_rate']} = Rs.{q['bw_cost']}")
    print(f"Color Pages    : {q['color_pages']} x Rs.{q['color_rate']} = Rs.{q['color_cost']}")
    print(f"Spiral Binding : {binding_label}")
    print(f"Copies         : {q['copies']}")
    print("-" * 32)
    print(f"FINAL TOTAL    : Rs.{q['grand_total']}")
    upi_link = f"upi://pay?pa={UPI_ID}&pn={quote('Bhatia Print Shop')}&am={q['grand_total']}&cu=INR"
    print(f"UPI Payment    : {upi_link}")


def prompt_interactive() -> argparse.Namespace:
    print("Bhatia Print Shop Smart Calculator (CLI)")
    name = input("Customer Name: ").strip() or "Customer"
    category = input("Category [normal/assignment] (normal): ").strip().lower() or "normal"
    total_pages = int(input("Total Pages: ").strip())
    print_type = input("Print Type [bw/color/mixed] (bw): ").strip().lower() or "bw"
    color_pages = input("Color page numbers/ranges (e.g. 1,3-5): ").strip() if print_type == "mixed" else ""
    sides = input("Sides [single/double] (single): ").strip().lower() or "single"
    copies = int(input("Copies [1]: ").strip() or "1")
    binding = input("Spiral Binding? [y/N]: ").strip().lower() == "y"
    return argparse.Namespace(
        name=name,
        category=category,
        pages=total_pages,
        type=print_type,
        color_pages=color_pages,
        sides=sides,
        copies=copies,
        binding=binding,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Bhatia Print Shop cost estimator CLI")
    parser.add_argument("--name", help="Customer name")
    parser.add_argument("--category", choices=["normal", "assignment"], default="normal", help="Document rate tier")
    parser.add_argument("--pages", type=int, help="Total page count")
    parser.add_argument("--type", choices=["bw", "color", "mixed"], default="bw", help="Print mode")
    parser.add_argument("--color-pages", default="", help="Color page numbers/ranges when --type mixed")
    parser.add_argument("--sides", choices=["single", "double"], default="single", help="Single or double sided")
    parser.add_argument("--copies", type=int, default=1, help="Number of copies")
    parser.add_argument("--binding", action="store_true", help="Include spiral binding")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.pages is None:
        args = prompt_interactive()
    try:
        quote_data = calculate_quote(
            name=args.name or "Customer",
            category=args.category,
            total_pages=args.pages,
            print_type=args.type,
            color_spec=args.color_pages,
            sides=args.sides,
            copies=args.copies,
            binding=args.binding,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print_receipt(quote_data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
