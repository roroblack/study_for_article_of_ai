# -*- coding: utf-8 -*-
"""서브에이전트 캐시 응답에서 HTML 코드블럭을 추출해 파일로 저장.
응답이 ```html ... ``` 블록 3개를 가지고 있다고 가정.
"""
import re, sys, os

def extract_html_blocks(text):
    """```html ... ``` 블록 모두 추출"""
    pattern = re.compile(r"```html\s*\n(.*?)```", re.DOTALL)
    return pattern.findall(text)

def main():
    if len(sys.argv) < 3:
        print("Usage: extract.py <cache_file> <output_dir> [filenames...]")
        sys.exit(1)
    cache_path = sys.argv[1]
    out_dir = sys.argv[2]
    fnames = sys.argv[3:] if len(sys.argv) > 3 else ["01_한글번역.html","02_분석리포트.html","03_핵심요약.html"]
    
    with open(cache_path, "r", encoding="utf-8") as f:
        text = f.read()
    
    blocks = extract_html_blocks(text)
    print(f"발견된 HTML 블록: {len(blocks)}개")
    
    for i, block in enumerate(blocks):
        if i >= len(fnames):
            break
        out = os.path.join(out_dir, fnames[i])
        with open(out, "w", encoding="utf-8") as f:
            f.write(block.strip())
        size = os.path.getsize(out)
        lines = block.count("\n")
        print(f"[OK] {fnames[i]} → {size:,} bytes / {lines} lines")

if __name__ == "__main__":
    main()
