#!/usr/bin/env python3
"""
Simple CLI lookup tool for the RouterIPHub open database.
Supports 252+ router models, 10 carrier ISP gateways, and 9 Wi-Fi extender portals.

Usage:
  python lookup.py <brand, model, or IP>
  python lookup.py --ip 192.168.50.1
  python lookup.py --brand Netgear
  python lookup.py --isp xfinity
  python lookup.py --extender mywifiext
"""
import argparse
import json
import os
import sys


DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')


def load_dataset(filename):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        return []
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def filter_routers(routers, query=None, ip=None, brand=None, model=None):
    matches = routers
    if query:
        q = query.lower()
        matches = [
            r for r in matches
            if q in r.get('brand', '').lower()
            or q in r.get('model_name', '').lower()
            or q == r.get('default_ip', '').lower()
        ]
    if ip:
        matches = [r for r in matches if r.get('default_ip') == ip]
    if brand:
        b = brand.lower()
        matches = [r for r in matches if b in r.get('brand', '').lower()]
    if model:
        m = model.lower()
        matches = [r for r in matches if m in r.get('model_name', '').lower()]
    return matches


def filter_isps(isps, query=None):
    if not query:
        return isps
    q = query.lower()
    return [
        i for i in isps
        if q in i.get('isp_name', '').lower()
        or q in i.get('gateway_name', '').lower()
        or q == i.get('default_ip', '').lower()
    ]


def filter_extenders(extenders, query=None):
    if not query:
        return extenders
    q = query.lower()
    return [
        e for e in extenders
        if q in e.get('domain', '').lower()
        or q in e.get('brand', '').lower()
        or q == e.get('fallback_ip', '').lower()
    ]


def print_results(matches, label):
    if not matches:
        print(f"No models found matching: '{label}'")
        return

    print(f"\nFound {len(matches)} matching model(s) for '{label}':\n" + "=" * 60)
    for r in matches[:20]:
        slug = r.get('slug', '')
        web_sheet = f"https://routeriphub.com/routers/{slug}/" if slug else "https://routeriphub.com/routers/"
        print(f"[{r.get('brand', 'Unknown')}] {r.get('model_name', 'Unknown')}")
        print(f"  - Gateway IP : {r.get('default_ip', '')}")
        print(f"  - Username   : {r.get('default_username') or '[Leave Blank]'}")
        print(f"  - Password   : {r.get('default_password') or '[Leave Blank]'}")
        print(f"  - Standard   : {r.get('wifi_standard', '')}")
        print(f"  - Web Sheet  : {web_sheet}\n")

    if len(matches) > 20:
        print(f"... and {len(matches) - 20} more models. Refine your query for narrower results.")


def print_isp_results(isps):
    print(f"\nFound {len(isps)} matching Carrier ISP Gateway(s):\n" + "=" * 60)
    for i in isps:
        print(f"[{i.get('isp_name')}] {i.get('gateway_name')}")
        print(f"  - Gateway IP : {i.get('default_ip')}")
        print(f"  - Web Portal : {i.get('web_address')}")
        print(f"  - Username   : {i.get('default_username')}")
        print(f"  - Password   : {i.get('default_password')}")
        print(f"  - Online Hub : https://routeriphub.com/isp/{i.get('slug')}/\n")


def print_extender_results(exts):
    print(f"\nFound {len(exts)} matching Wi-Fi Range Extender(s):\n" + "=" * 60)
    for e in exts:
        print(f"[{e.get('brand')}] {e.get('title')}")
        print(f"  - Setup Domain: {e.get('domain')}")
        print(f"  - Fallback IP : {e.get('fallback_ip')}")
        print(f"  - Credentials : {e.get('default_user')} / {e.get('default_pass')}")
        print(f"  - Online Hub  : https://routeriphub.com/extenders/{e.get('slug')}/\n")


def main():
    parser = argparse.ArgumentParser(description="CLI lookup tool for the RouterIPHub open database.")
    parser.add_argument("query", nargs="?", help="Brand, model name, or default gateway IP")
    parser.add_argument("--ip", help="Filter by exact default gateway IP (e.g. 192.168.50.1)")
    parser.add_argument("--brand", help="Filter by brand name (e.g. Netgear)")
    parser.add_argument("--model", help="Filter by model name (e.g. AX55)")
    parser.add_argument("--isp", help="Search ISP carrier gateways (e.g. Xfinity, AT&T)")
    parser.add_argument("--extender", help="Search Wi-Fi range extenders (e.g. mywifiext, tplink)")
    args = parser.parse_args()

    if not any([args.query, args.ip, args.brand, args.model, args.isp, args.extender]):
        parser.print_help()
        print("\nExamples:")
        print("  python examples/lookup.py Netgear")
        print("  python examples/lookup.py --ip 192.168.50.1")
        print("  python examples/lookup.py --brand ASUS")
        print("  python examples/lookup.py --isp Xfinity")
        print("  python examples/lookup.py --extender mywifiext")
        sys.exit(1)

    if args.isp:
        isps = load_dataset('isps.json')
        print_isp_results(filter_isps(isps, args.isp))
        return

    if args.extender:
        exts = load_dataset('extenders.json')
        print_extender_results(filter_extenders(exts, args.extender))
        return

    routers = load_dataset('routers.json')
    matches = filter_routers(routers, query=args.query, ip=args.ip, brand=args.brand, model=args.model)
    label = " ".join(p for p in [args.query, args.ip, args.brand, args.model] if p)
    print_results(matches, label)


if __name__ == '__main__':
    main()
