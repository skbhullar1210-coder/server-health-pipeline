#include <stdio.h>
#include <stdlib.h>

int main(int argc, char *argv[]) {
    if (argc < 3) {
        fprintf(stderr, "Usage: %s <input.csv> <output.csv>\n", argv[0]);
        return 1;
    }
    FILE *in = fopen(argv[1], "r");
    FILE *out = fopen(argv[2], "w");
    if (!in || !out) {
        fprintf(stderr, "Error opening input or output file\n");
        return 1;
    }

    char line[256], sid[32], ts[64];
    double cpu, temp, prev1 = 0.0, prev2 = 0.0;
    int ram, count = 0;

    fgets(line, sizeof(line), in);
    fprintf(out, "server_id,timestamp,cpu_pct,ram_mb,temp_c,rolling_cpu,thermal_index\n");

    while (fscanf(in, "%31[^,],%63[^,],%lf,%d,%lf\n", sid, ts, &cpu, &ram, &temp) == 5) {
        double rolling = (count == 0) ? cpu : (count == 1) ? (cpu + prev1) / 2.0 : (cpu + prev1 + prev2) / 3.0;
        double thermal_index = (cpu * 0.6) + (temp * 0.4);
        fprintf(out, "%s,%s,%.2f,%d,%.1f,%.2f,%.2f\n", sid, ts, cpu, ram, temp, rolling, thermal_index);
        prev2 = prev1;
        prev1 = cpu;
        count++;
    }

    fclose(in);
    fclose(out);
    return 0;
}
