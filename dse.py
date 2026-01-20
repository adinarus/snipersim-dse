import subprocess
import os

l1_dcache_associativity = [1, 2, 4, 6, 8, 16, 32, 64]
l1_dcache_cache_size = [1, 2, 4, 8, 16, 24, 32, 64, 128, 256, 512, 1024, 2048, 4096] #kb
invalid_log = "invalid_configs.log"

for assoc in l1_dcache_associativity:
    for size in l1_dcache_cache_size:
        name = f"assoc_{assoc}_size_{size}"
        outdir = f"/home/vboxuser/simulations/snipersim-dse/explorer_results/{name}"
        os.makedirs(outdir, exist_ok=True)

        print("Running assoc =", assoc, "size =", size, "KB\n")

        result = subprocess.run(
            [
                "/home/vboxuser/snipersim/run-sniper",
                "--power",
                "-v",
                "-n", "1",
                "-c", "/home/vboxuser/snipersim/config/gainestown.cfg",
                "-c", f"perf_model/l1_dcache/associativity={assoc}",
                "-c", f"perf_model/l1_dcache/cache_size={size}",
                "-d", outdir,
                "--roi",
                "--",
                "/home/vboxuser/snipersim/test/fft/fft",
                "-p", "1"
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        powerstack_path = outdir + "/powerstack.txt"

        if result.returncode != 0 or not os.path.exists(powerstack_path):
            print("invalid configuration")

            # save invalid config name
            with open(invalid_log, "a") as f:
                f.write(name + "\n")

        else:
            print("valid configuration")

