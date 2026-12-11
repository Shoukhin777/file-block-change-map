# Created and owned by Shoukhin.
"""Read-only fixed-block comparison for stable local regular files."""
import argparse,json,os,stat
MAX_BLOCK=8*1024*1024
def checked_open(path):
    initial=os.lstat(path)
    if not regular(initial):raise ValueError("regular non-reparse file required")
    flags=os.O_RDONLY|getattr(os,"O_BINARY",0)|getattr(os,"O_NOFOLLOW",0)|getattr(os,"O_NONBLOCK",0)
    fd=os.open(path,flags)
    try:
        actual=os.fstat(fd)
        # Windows path metadata can disagree with handle creation time.
        # Compare identity, size and modification time; use full handle
        # signatures before and after reading on every platform.
        include_ctime=os.name!="nt"
        if not regular(actual) or signature(initial,include_ctime)!=signature(actual,include_ctime):raise ValueError("file changed before open")
        return os.fdopen(fd,"rb"),actual
    except BaseException:
        os.close(fd);raise
def regular(s):
    return stat.S_ISREG(s.st_mode) and not (getattr(s,"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400))
def signature(s,include_ctime=True):
    base=(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
    return base+(s.st_ctime_ns,) if include_ctime else base
def compare(a,b,block_size=65536):
    if type(block_size) is not int or not 1<=block_size<=MAX_BLOCK:raise ValueError("invalid block size")
    f,sa=checked_open(a)
    with f:
        g,sb=checked_open(b)
        with g:
            offset=changed=span=blocks=0;ranges=[];last=None;range_count=0
            while offset<max(sa.st_size,sb.st_size):
                x=f.read(block_size);y=g.read(block_size)
                length=max(len(x),len(y))
                if not length:raise ValueError("file shortened during read")
                blocks+=1
                if x!=y:
                    changed+=1;span+=length
                    if last is not None and last[1]==offset:last[1]=offset+length
                    else:
                        last=[offset,offset+length];range_count+=1
                        if len(ranges)<10000:ranges.append(last)
                offset+=length
                if offset>max(sa.st_size,sb.st_size):raise ValueError("file grew during read")
            if signature(os.fstat(f.fileno()))!=signature(sa) or signature(os.fstat(g.fileno()))!=signature(sb):raise ValueError("file changed during read")
    return {"size_a":sa.st_size,"size_b":sb.st_size,"block_size":block_size,"blocks_compared":blocks,"changed_blocks":changed,
            "changed_span_bytes":span,"range_count":range_count,"ranges":ranges,"ranges_truncated":range_count>len(ranges),"identical":changed==0}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("before");p.add_argument("after");p.add_argument("--block-size",type=int,default=65536);a=p.parse_args()
    try:r=compare(a.before,a.after,a.block_size);print(json.dumps(r,indent=2));return 0 if r["identical"] else 1
    except (OSError,ValueError):p.error("unable to compare stable regular files")
if __name__=="__main__":raise SystemExit(main())
