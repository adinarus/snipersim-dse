import os
import subprocess
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

root = "/home/vboxuser/simulations/snipersim-dse"
explorer_dir = root + "/explorer_results"
output = root + "/analyzer_results"
invalid_log = root + "/invalid_configs.log"
parameters = ["Cycles", "IPC", "L1D_Miss", "L2_Miss", "L3_Miss", "Energy"]
os.makedirs(output, exist_ok=True)

def extract_values(folder):
    sim_file = explorer_dir + "/" + folder + "/sim.out"
    power_file = explorer_dir + "/" + folder + "/powerstack.txt"

    cycles = subprocess.check_output(
        f"grep '^  Cycles' '{sim_file}' | awk -F'|' '{{print $2}}' | xargs",
        shell=True, text=True)

    ipc = subprocess.check_output(
        f"grep '^  IPC' '{sim_file}' | awk -F'|' '{{print $2}}' | xargs",
        shell=True, text=True)
        
    #-a3 = ia 3 linii dupa linia cache l1-d, tail -1 o tine doar pe ultima, awk -F'|' = split dupa | si printeaza al doilea param, tr -d '%' elimina % de la miss rate
    l1d = subprocess.check_output(
        f"grep -A3 'Cache L1-D' '{sim_file}' | tail -1 | awk -F'|' '{{print $2}}' | tr -d '%' | xargs",
        shell=True, text=True)

    l2 = subprocess.check_output(
        f"grep -A3 'Cache L2' '{sim_file}' | tail -1 | awk -F'|' '{{print $2}}' | tr -d '%' | xargs",
        shell=True, text=True)

    l3 = subprocess.check_output(
        f"grep -A3 'Cache L3' '{sim_file}' | tail -1 | awk -F'|' '{{print $2}}' | tr -d '%' | xargs",
        shell=True, text=True)

    energy = subprocess.check_output(
        f"grep 'total' '{power_file}' | awk '{{print $4}}' | tr -d ' '",
        shell=True, text=True)
        
    return {
        "Cycles": int(cycles),
        "IPC": float(ipc),
        "L1D_Miss": float(l1d),
        "L2_Miss": float(l2),
        "L3_Miss": float(l3),
        "Energy": float(energy)
    }

def main():
    # add to list invalid configs
    invalid_configs = []
    if os.path.exists(invalid_log):
        with open(invalid_log) as f:
            for line in f:
                invalid_configs.append(line.strip())
    # add to list folders
    folders = []
    for d in os.listdir(explorer_dir):
        full_path = os.path.join(explorer_dir, d)
        if os.path.isdir(full_path):
            folders.append(d)

    rows = []

    for folder in folders:
        assoc = int(folder.split("_")[1])
        size = int(folder.split("_")[3])

        row = {
            "Associativity": assoc,
            "Cache_Size": size,
            "Cycles": None,
            "IPC": None,
            "L1D_Miss": None,
            "L2_Miss": None,
            "L3_Miss": None,
            "Energy": None
        }
        
        # only extract values for valid configs, table is blank for the rest
        if folder not in invalid_configs:
            values = extract_values(folder)
            row.update(values)

        rows.append(row)

    df = pd.DataFrame(rows)

    for metric_name in parameters:
        # from df take only one metric at a time
        metric_df = df[["Associativity", "Cache_Size", metric_name]]
        
        # save csv and heatmap
        path = output + "/" + metric_name + ".csv"
        metric_df.to_csv(path, index=False)
        print("Saved CSV:", path)

        heatmap_table = metric_df.pivot(
            index="Associativity", #rows
            columns="Cache_Size",
            values=metric_name
        )

        plt.figure(figsize=(16, 10))
        sns.heatmap(
            heatmap_table,
            annot=True, # text in patratele
            fmt=".2f", # 2 decimals
            cmap="viridis",
            annot_kws={"size": 8}
        )

        plot_title = f"{metric_name} Heatmap"
        plt.title(plot_title)
        plt.xlabel("Cache Size (KB)")
        plt.ylabel("Associativity")
        plt.tight_layout()

        # Save figure
        output_path = os.path.join(output,f"{metric_name}_heatmap.png")
        plt.savefig(output_path)
        plt.close()

        print("Saved heatmap:", output_path)

if __name__ == "__main__":
    main()

