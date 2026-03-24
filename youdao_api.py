import os
import sys
import json
import argparse
import requests

COOKIES = os.getenv("YOUDAO_COOKIE")
BASE_URL = "https://note.youdao.com"

def extract_cookie_by_name(cookie_string, name):
    import re
    pattern = rf"{re.escape(name)}=([^;]+)"
    match = re.search(pattern, cookie_string)
    return match.group(1).strip() if match else None

def build_headers(extra_cookie=None):
    if not COOKIES:
        print("Error: YOUDAO_COOKIE environment variable is not set.", file=sys.stderr)
        print("Set it to the full cookie string from browser F12 Network panel.", file=sys.stderr)
        sys.exit(1)
    cstk = extract_cookie_by_name(COOKIES, "YNOTE_CSTK")
    login = extract_cookie_by_name(COOKIES, "YNOTE_LOGIN")
    sess = extract_cookie_by_name(COOKIES, "YNOTE_SESS")
    if not all([cstk, login, sess]):
        print("Error: Cookie must contain YNOTE_CSTK, YNOTE_LOGIN, and YNOTE_SESS.", file=sys.stderr)
        sys.exit(1)
    cookie_header = COOKIES.strip()
    if extra_cookie:
        cookie_header += "; " + extra_cookie
    return {
        "Cookie": cookie_header,
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://note.youdao.com/",
        "Origin": "https://note.youdao.com",
        "X-Requested-With": "XMLHttpRequest",
        "Accept": "application/json, text/plain, */*",
    }

def get_cstk():
    return extract_cookie_by_name(COOKIES, "YNOTE_CSTK")

def get_root_dir():
    # Attempt to get the root directory, but it might fail with 400 for some account types
    cstk = get_cstk()
    url = f"{BASE_URL}/yws/api/personal/file?method=getByPath&keyfrom=web&cstk={cstk}"
    headers = build_headers()
    data = {"file": "/", "method": "getByPath", "keyfrom": "web", "cstk": cstk}
    response = requests.post(url, headers=headers, data=data)
    
    if response.status_code == 400:
        url_get = f"{BASE_URL}/yws/api/personal/file?method=getByPath&keyfrom=web&file=%2F&cstk={cstk}"
        response = requests.get(url_get, headers=headers)
        
    if response.status_code != 200:
        print("Warning: Failed to get root directory via API. You may need to specify --dir explicitly.", file=sys.stderr)
        print("Tip: You can get your directory ID from the web URL (e.g., https://note.youdao.com/web/#/file/DIR_ID/...)", file=sys.stderr)
        sys.exit(1)
        
    response.raise_for_status()
    data = response.json()
    return data.get("fileEntry", {}).get("id")

def list_files(dir_id=None):
    if not dir_id:
        dir_id = get_root_dir()
    cstk = get_cstk()
    url = f"{BASE_URL}/yws/api/personal/file/{dir_id}?all=true&f=true&len=100&sort=1&isReverse=false&method=listPageByParentId&keyfrom=web&cstk={cstk}"
    headers = build_headers()
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"Error in list_files: {response.text}", file=sys.stderr)
    response.raise_for_status()
    data = response.json()
    files = []
    for entry in data if isinstance(data, list) else data.get("entries", []):
        file_entry = entry.get("fileEntry", {})
        files.append({
            "id": file_entry.get("id"),
            "name": file_entry.get("name"),
            "is_dir": file_entry.get("dir"),
            "parent_id": file_entry.get("parentId"),
            "path": file_entry.get("path"),
        })
    return files

def search_notes(keyword):
    cstk = get_cstk()
    url = f"{BASE_URL}/yws/api/personal/search"
    params = {"method": "searchArticle", "keyfrom": "web", "cstk": cstk, "word": keyword, "size": 20, "start": 0}
    headers = build_headers()
    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()
    return response.json()

def read_note(file_id):
    cstk = get_cstk()
    url = f"{BASE_URL}/yws/api/personal/sync?method=download&keyfrom=web&cstk={cstk}"
    headers = build_headers()
    data = {"fileId": file_id, "version": -1, "convert": "true", "keyfrom": "web"}
    response = requests.post(url, headers=headers, data=data)
    
    if response.status_code == 400:
        url_get = f"{BASE_URL}/yws/api/personal/sync?method=download&keyfrom=web&id={file_id}&cstk={cstk}"
        response = requests.get(url_get, headers=headers)
        
    response.raise_for_status()
    content_type = response.headers.get("Content-Type", "")
    if "json" in content_type or "text" in content_type:
        try:
            return json.dumps(response.json(), ensure_ascii=False, indent=2)
        except Exception:
            pass
    return response.text

def create_note(title, content, parent_dir=None):
    cstk = get_cstk()
    if not parent_dir:
        parent_dir = get_root_dir()
    url = f"{BASE_URL}/yws/api/personal/file"
    params = {"method": "create", "keyfrom": "web", "dir": parent_dir, "cstk": cstk}
    payload = {"title": title, "content": content, "author": "ClawHub Agent"}
    headers = build_headers()
    headers["Content-Type"] = "application/x-www-form-urlencoded"
    data_str = "&".join(f"{k}={requests.utils.quote(str(v))}" for k, v in payload.items())
    response = requests.post(url, headers=headers, params=params, data=data_str)
    response.raise_for_status()
    return response.json()

def clip_url(url_to_clip):
    cstk = get_cstk()
    post_url = f"{BASE_URL}/yws/api/personal/clipper/webpush"
    params = {"method": "push", "keyfrom": "web", "cstk": cstk}
    payload = {"url": url_to_clip}
    headers = build_headers()
    headers["Content-Type"] = "application/x-www-form-urlencoded"
    data_str = "url=" + requests.utils.quote(url_to_clip)
    response = requests.post(post_url, headers=headers, params=params, data=data_str)
    response.raise_for_status()
    return response.json()

def read_all_in_dir(dir_id):
    files = list_files(dir_id)
    results = []
    for f in files:
        if not f.get("is_dir"):
            try:
                content = read_note(f["id"])
                results.append({
                    "title": f["name"],
                    "id": f["id"],
                    "content": content
                })
            except Exception as e:
                results.append({
                    "title": f["name"],
                    "id": f["id"],
                    "error": str(e)
                })
    return results

def main():
    parser = argparse.ArgumentParser(description="Youdao Note CLI for ClawHub Skill (Cookie-based)")
    subparsers = parser.add_subparsers(dest="command", required=True)

    list_parser = subparsers.add_parser("list", help="List files in a directory")
    list_parser.add_argument("--dir", type=str, help="Directory ID (default: root)", default=None)

    search_parser = subparsers.add_parser("search", help="Search notes by keyword")
    search_parser.add_argument("keyword", type=str, help="Keyword to search for")

    read_parser = subparsers.add_parser("read", help="Read a note by file ID")
    read_parser.add_argument("file_id", type=str, help="File ID of the note")

    read_all_parser = subparsers.add_parser("read_all", help="Read all notes in a directory")
    read_all_parser.add_argument("dir_id", type=str, help="Directory ID")

    create_parser = subparsers.add_parser("create", help="Create a new note")
    create_parser.add_argument("title", type=str, help="Note title")
    create_parser.add_argument("content", type=str, help="Note content")
    create_parser.add_argument("--dir", type=str, help="Parent directory ID", default=None)

    clip_parser = subparsers.add_parser("clip", help="Clip a URL to Youdao Note")
    clip_parser.add_argument("url", type=str, help="URL to clip")

    args = parser.parse_args()

    try:
        if args.command == "list":
            result = list_files(args.dir)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif args.command == "search":
            result = search_notes(args.keyword)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif args.command == "read":
            result = read_note(args.file_id)
            print(result)
        elif args.command == "read_all":
            result = read_all_in_dir(args.dir_id)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif args.command == "create":
            result = create_note(args.title, args.content, args.dir)
            print(json.dumps(result, ensure_ascii=False, indent=2))
        elif args.command == "clip":
            result = clip_url(args.url)
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except requests.HTTPError as e:
        print(f"HTTP Error {e.response.status_code}: {e.response.text}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error executing {args.command}: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
