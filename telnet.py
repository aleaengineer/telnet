import asyncio
import telnetlib3
import argparse

HOST = '192.168.100.1'
USER = 'root'
PASSWORD = 'admin'

def parse_args():
    parser = argparse.ArgumentParser(description="ONT Unlock Tool - AFNALINK")
    parser.add_argument("--mode", choices=["1", "2"], required=True)
    return parser.parse_args()

async def run(mode):
    print("[+] Connecting to", HOST)

    reader, writer = await telnetlib3.open_connection(
        HOST,
        23,
        shell=None,
        connect_minwait=0.2,
        connect_maxwait=1
    )

    async def read_until(keyword, timeout=10):
        buf = ''
        try:
            while keyword.lower() not in buf.lower():
                data = await asyncio.wait_for(reader.read(1024), timeout)
                if not data:
                    break
                buf += data
        except asyncio.TimeoutError:
            pass
        return buf

    async def send(cmd, delay=1):
        print(">>", cmd)
        writer.write(cmd + '\n')
        await asyncio.sleep(delay)

    # Login
    await read_until("login")
    await send(USER)

    await read_until("password")
    await send(PASSWORD)

    print("[+] Login OK")

    # su tanpa password
    await send("su", 1)
    print("[+] Superuser OK")

    # mode selection
    if mode == "1":
        await send("set upport mode 1", 2)
    elif mode == "2":
        await send("set upport mode 2", 2)
    elif mode == "both":
        await send("set upport mode 1", 2)
        await send("set upport mode 2", 2)

    await send("quit", 1)
    await send("reset", 1)

    print("[✓] DONE. Router restarting...")

    writer.close()

if __name__ == "__main__":
    args = parse_args()
    asyncio.run(run(args.mode))
