import argparse
import time
import serial

def main():
    p=argparse.ArgumentParser(description="Send one ASCII trigger to the selected XIAO USB CDC port.")
    p.add_argument("port")
    p.add_argument("--count",type=int,default=1)
    p.add_argument("--interval",type=float,default=0.15)
    args=p.parse_args()
    if args.count<1 or args.interval<0.15:
        p.error("count must be positive and interval >= 0.15 s")
    with serial.Serial(args.port,115200,timeout=1,write_timeout=1) as s:
        time.sleep(0.25)
        for _ in range(args.count):
            s.write(b"1")
            s.flush()
            time.sleep(args.interval)

if __name__=="__main__":
    main()
