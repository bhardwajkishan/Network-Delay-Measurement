import subprocess
import statistics

# Mapping names to IPs (cleaner output)
hosts = {
    "Host-2": "10.0.0.2",
    "Host-3": "10.0.0.3",
    "Host-4": "10.0.0.4"
}


def ping_host(host):
    """
    Ping a host and extract RTT values.
    First packet is ignored (ARP delay).
    """
    result = subprocess.run(
        ["ping", "-c", "5", host],  # 5 pings (1 will be discarded)
        capture_output=True,
        text=True
    )

    lines = result.stdout.split("\n")
    rtts = []

    for line in lines:
        if "time=" in line:
            try:
                time = float(line.split("time=")[1].split(" ")[0])
                rtts.append(round(time, 2))
            except:
                pass

    # Remove first RTT (ARP delay spike)
    if len(rtts) > 1:
        rtts = rtts[1:]

    return rtts


def analyze(rtts):
    """
    Calculate statistics safely.
    """
    if len(rtts) == 0:
        return {"min": 0, "max": 0, "avg": 0, "std": 0}

    return {
        "min": round(min(rtts), 2),
        "max": round(max(rtts), 2),
        "avg": round(sum(rtts) / len(rtts), 2),
        "std": round(statistics.stdev(rtts), 2) if len(rtts) > 1 else 0
    }


print("===== Network Delay Measurement Tool =====\n")

results = {}

# Loop through hosts
for name, ip in hosts.items():
    print(f"Pinging {name}...")

    rtts = ping_host(ip)
    stats = analyze(rtts)

    results[name] = stats

    print(f"RTT Values: {rtts}")
    print(f"Min RTT: {stats['min']} ms")
    print(f"Max RTT: {stats['max']} ms")
    print(f"Avg RTT: {stats['avg']} ms")
    print(f"Std Dev: {stats['std']}\n")


print("\n===== Comparison of Hosts =====\n")

for host, stats in results.items():
    print(f"{host} --> Avg RTT: {stats['avg']} ms | Std Dev: {stats['std']}")


# Best = lowest avg RTT
best = min(results, key=lambda x: results[x]['avg'])

# Worst = highest avg RTT
worst = max(results, key=lambda x: results[x]['avg'])

print("\n===== Final Analysis =====")
print(f"Best Network Performance: {best}")
print(f"Worst Network Performance: {worst}")
