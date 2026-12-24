"""Download the T20 match files from cricsheet.org into raw/ (about 60 MB)."""
import urllib.request, concurrent.futures as cf
from settings import RAW, FILES
def get(f):
    r = urllib.request.Request(f"https://cricsheet.org/downloads/{f}_csv2.zip", headers={"User-Agent": "Mozilla/5.0"}); (RAW / f"{f}.zip").write_bytes(urllib.request.urlopen(r, timeout=90).read()); return f
if __name__ == "__main__":
    RAW.mkdir(exist_ok=True)
    with cf.ThreadPoolExecutor(4) as ex: print(*ex.map(get, FILES))
