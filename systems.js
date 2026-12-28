// Data Seeker · Jordan Holmes · See LICENSE. Documentation snapshot 2026-12-28.
globalThis.DS_SYSTEMS = [
  {
    "id": "spark-fe",
    "name": "NVIDIA DGX Spark · Founders Edition P4242",
    "platform": "gb10",
    "lan": 10,
    "bw": 273,
    "cpu": "GB10 Arm64. Ten Cortex-X925 and ten A725 cores. L2 per core 2 MB and 512 KB respectively. NVIDIA lists 16 MB and 8 MB L3 for the performance and efficiency clusters.",
    "gpu": "Blackwell, 6,144 CUDA cores, fifth-generation Tensor and fourth-generation RT cores, two copy engines. Up to 1 PFLOP at sparse FP4. One NVENC and one NVDEC.",
    "memory": "128 GB shared LPDDR5X, 16 channels, 256-bit, 8,533 MT/s. 8,533 × 256 / 8,000 ≈ 273.06 GB/s theoretical. The OS and GPU share one pool.",
    "storage": "Hardware guide lists 1 and 4 TB self-encrypting M.2 NVMe. A 4 TB sample used a Samsung PM9E1 2242. Check the exact SKU.",
    "io": "Four USB-C including one power input. Up to three DP Alt Mode displays, HDMI 2.1a with audio. Peripheral USB-C 5 V / 3 A per port, 30 W aggregate. Simultaneous 3 × 15 W would exceed that budget.",
    "network": "10 GbE RJ45 plus two ConnectX-7 QSFP connectors, Wi-Fi 7 and Bluetooth 5.4. NVIDIA rates ConnectX at 200 Gbit/s. Do not add port speeds for one NAS transfer.",
    "chassis": "150 × 150 × 50.5 mm, 1.2 kg. NVIDIA DGX OS. Grounded supply required.",
    "thermal": "5–30 °C ideal ambient, 10–90% RH non-condensing. 140 W SoC TDP, 100 W design allowance for other loads. Automatic fans, clock reduction and thermal shutdown. Keep horizontal, front and rear vents clear.",
    "supply": "External 240 W, 48 V / 5 A DC input. One Delta ADP-240LB B label shows 100–120 V AC at 3.1 A or 200–240 V at 1.56 A, 50–60 Hz. Other DC profiles include 36/28/20 V at 5 A and 15/9/5 V at 3 A. One profile at a time.",
    "cord": "Observed Chinese-market sample only: grounded regional AC plug, about 0.94 m to IEC C5 mating with a C6 inlet. Captive USB-C lead about 1.8 m. Verify the local cord markings. NVIDIA requires its supplied cord, adapter and grounded outlet.",
    "watts": 240,
    "dcV": 48,
    "dcA": 5,
    "acA": 3.1,
    "notes": "One teardown found eight SK hynix H58G78CK8BX185 16 GB packages, an MT7925 radio, INA238 power monitor and CYPD8229 USB-C controller. Sample adapter featured Infineon XDPS2201D1 and Weltrend WT6678F. Component sourcing can change.",
    "sources": [
      {
        "label": "NVIDIA · system and thermal limits",
        "url": "https://docs.nvidia.com/dgx/dgx-spark/hardware.html"
      },
      {
        "label": "NVIDIA · P4242 ratings and safety",
        "url": "https://docs.nvidia.com/dgx/dgx-spark/compliance.html"
      },
      {
        "label": "NVIDIA · CPU and GPU",
        "url": "https://docs.nvidia.com/dgx/dgx-spark-porting-guide/latest/overview.html"
      },
      {
        "label": "NVIDIA · ports and approved cables",
        "url": "https://www.nvidia.com/en-us/products/workstations/dgx-spark/"
      },
      {
        "label": "ChargerLAB · one supply label",
        "url": "https://www.chargerlab.com/teardown-of-the-nvidia-dgx-spark-original-240w-usb-c-power-adapter"
      },
      {
        "label": "ChargerLAB · one 4 TB board",
        "url": "https://www.chargerlab.com/teardown-of-nvidia-dgx-spark-4tb/"
      }
    ],
    "ram": 128
  },
  {
    "id": "asus-gx10-128",
    "name": "ASUS Ascent GX10 · 128 GB",
    "ram": 128,
    "platform": "gb10",
    "lan": 10,
    "bw": 273,
    "cpu": "NVIDIA GB10 Grace Blackwell, 20 Arm cores (10 Cortex-X925 + 10 Cortex-A725). NVLink-C2C links CPU and GPU.",
    "gpu": "Integrated Blackwell, fifth-generation Tensor and fourth-generation RT cores. Peak 1 PFLOP at sparse FP4. One NVENC and one NVDEC.",
    "io": "3 USB-C 20 Gbit/s ports with DisplayPort 2.1, one USB-C PD 3.1 EPR input, HDMI 2.1, Kensington slot. USB output is 5 V × 3 A per port, 30 W total per manual.",
    "network": "10 GbE RJ45, separate ConnectX-7 rated 200 Gbit/s with QSFP (manual calls for a cable under 3 m), Wi-Fi 7 2×2, Bluetooth 5.4 LE.",
    "chassis": "150 × 150 × 51 mm, 1.48 kg. NVIDIA DGX OS.",
    "thermal": "Two fans with seven levels, five heat pipes and bottom intake. The family manual specifies 0–35 °C for system and adapter.",
    "supply": "ASUS rates the adapter at 240 W. The family manual specifies 100–240 V AC at 50–60 Hz and 48 V DC at 5 A. A separate ASUS port graphic lists 180 W input. Verify the shipped label and revision before relying on either limit.",
    "cord": "Power cord included. Regional plug, mains current, wire gauge and cord rating unverified. Use the supplied adapter. The 5 A figure describes the DC path.",
    "watts": 240,
    "dcV": 48,
    "dcA": 5,
    "acA": null,
    "sources": [
      {
        "label": "ASUS · 64 and 128 GB configuration table",
        "url": "https://www.asus.com/ca-en/business/resources/news/asus-ascent-gx10-64gb/"
      },
      {
        "label": "ASUS Canada · physical specifications",
        "url": "https://www.asus.com/ca-en/networking-iot-servers/desktop-ai-supercomputer/ultra-small-ai-supercomputers/asus-ascent-gx10/techspec/"
      },
      {
        "label": "ASUS · GX10 manual E26276",
        "url": "https://www.asus.com/networking-iot-servers/desktop-ai-supercomputer/ultra-small-ai-supercomputers/asus-ascent-gx10/helpdesk_manual?model2Name=ASUS-Ascent-GX10"
      },
      {
        "label": "GX10 manual transcription · USB, power and temperature",
        "url": "https://www.notice-facile.com/en/manual/755792/asus%2Bascent-gx10"
      },
      {
        "label": "ASUS · storage revisions and cooling",
        "url": "https://www.asus.com/us/business/resources/news/asus-ascent-gx10-personal-ai-supercomputer/"
      },
      {
        "label": "ASUS · Canadian I/O diagram",
        "url": "https://www.asus.com/ca-en/networking-iot-servers/desktop-ai-supercomputer/ultra-small-ai-supercomputers/asus-ascent-gx10/"
      }
    ],
    "memory": "128 GB coherent LPDDR5X-8533, 256-bit. Up to 273 GB/s.",
    "storage": "One M.2 slot. ASUS lists 1, 2 and 4 TB NVMe. The original announcement describes M.2 2242 Gen4 ×4 at 1 and 2 TB, Gen5 ×4 at 4 TB. Its later table lists Gen4 for all three. Verify the 4 TB SKU.",
    "notes": "Single-node profile. ASUS does not support user SSD swaps. Two linked nodes need distributed software."
  },
  {
    "id": "asus-gx10-sg-128",
    "name": "ASUS Ascent GX10 · 128 GB (Singapore SKUs)",
    "ram": 128,
    "platform": "gb10",
    "lan": 10,
    "bw": 273,
    "cpu": "NVIDIA GB10 Grace Blackwell, 20 Arm cores (10 Cortex-X925 + 10 Cortex-A725). NVLink-C2C links CPU and GPU.",
    "gpu": "Integrated Blackwell, fifth-generation Tensor and fourth-generation RT cores. Peak 1 PFLOP at sparse FP4. One NVENC and one NVDEC.",
    "io": "3 USB-C 20 Gbit/s ports with DisplayPort 2.1, one USB-C PD 3.1 EPR input, HDMI 2.1, Kensington slot. USB output is 5 V × 3 A per port, 30 W total per manual.",
    "network": "10 GbE RJ45, separate ConnectX-7 rated 200 Gbit/s with QSFP (manual calls for a cable under 3 m), Wi-Fi 7 2×2, Bluetooth 5.4 LE.",
    "chassis": "150 × 150 × 51 mm and 1.48 kg per family sheet. Singapore lists Ubuntu Linux on the 2 TB and 4 TB configurations.",
    "thermal": "Two fans with seven levels, five heat pipes and bottom intake. The family manual specifies 0–35 °C for system and adapter.",
    "supply": "ASUS rates the adapter at 240 W. The family manual specifies 100–240 V AC at 50–60 Hz and 48 V DC at 5 A. A separate ASUS port graphic lists 180 W input. Verify the shipped label and revision before relying on either limit.",
    "cord": "Power cord included. Regional plug, mains current, wire gauge and cord rating unverified. Use the supplied adapter. The 5 A figure describes the DC path.",
    "watts": 240,
    "dcV": 48,
    "dcA": 5,
    "acA": null,
    "sources": [
      {
        "label": "ASUS Singapore · 1 TB model",
        "url": "https://sg.store.asus.com/asus-ascent-gx10-1tb-gx10-gg0007bn.html"
      },
      {
        "label": "ASUS Singapore · 2 TB model",
        "url": "https://sg.store.asus.com/rog/asus-ascent-gx10-2tb-gx10-gg0030bn.html"
      },
      {
        "label": "ASUS Singapore · 4 TB model",
        "url": "https://sg.store.asus.com/asus-ascent-gx10-4tb-gx10-gg0031bn.html"
      },
      {
        "label": "ASUS · 64 and 128 GB configuration table",
        "url": "https://www.asus.com/ca-en/business/resources/news/asus-ascent-gx10-64gb/"
      },
      {
        "label": "ASUS Canada · physical specifications",
        "url": "https://www.asus.com/ca-en/networking-iot-servers/desktop-ai-supercomputer/ultra-small-ai-supercomputers/asus-ascent-gx10/techspec/"
      },
      {
        "label": "ASUS · GX10 manual E26276",
        "url": "https://www.asus.com/networking-iot-servers/desktop-ai-supercomputer/ultra-small-ai-supercomputers/asus-ascent-gx10/helpdesk_manual?model2Name=ASUS-Ascent-GX10"
      },
      {
        "label": "GX10 manual transcription · USB, power and temperature",
        "url": "https://www.notice-facile.com/en/manual/755792/asus%2Bascent-gx10"
      },
      {
        "label": "ASUS · storage revisions and cooling",
        "url": "https://www.asus.com/us/business/resources/news/asus-ascent-gx10-personal-ai-supercomputer/"
      },
      {
        "label": "ASUS · Canadian I/O diagram",
        "url": "https://www.asus.com/ca-en/networking-iot-servers/desktop-ai-supercomputer/ultra-small-ai-supercomputers/asus-ascent-gx10/"
      }
    ],
    "memory": "128 GB listed as LPDDR5 by ASUS Singapore. ASUS family documentation specifies LPDDR5X-8533, 256-bit and up to 273 GB/s. Confirm the module revision.",
    "storage": "Singapore lists PCIe 4.0 M.2 NVMe in GX10-GG0007BN (1 TB), GX10-GG0030BN (2 TB) and GX10-GG0031BN (4 TB).",
    "notes": "Regional model codes. I/O, cooling and power are family specifications. Verify the shipped regional cord and nameplate. The 4 TB Singapore listing agrees with the 2026 family table on Gen4."
  },
  {
    "id": "dell-fcm1253-128",
    "name": "Dell Pro Max / Pro Precision GB10 FCM1253 · 128 GB",
    "platform": "gb10",
    "ram": 128,
    "lan": 10,
    "bw": 273,
    "cpu": "GB10 Grace Blackwell with 10 Arm Cortex-X925 and 10 Cortex-A725 cores. Dell rates the processor at 140 W and lists 16 MB cache.",
    "gpu": "Integrated NVIDIA Blackwell. The GB10 reference lists 6,144 CUDA cores, Tensor generation 5 and RT generation 4.",
    "memory": "128 GB unified LPDDR5x at up to 8,533 MT/s. Dell quotes up to 273 GB/s.",
    "storage": "One M.2 slot. Canadian options include Gen4 x4 2230 TLC 1 TB, 2230 QLC 2 TB and 2242 TLC 4 TB with Opal encryption.",
    "io": "One USB-C power input plus three 20 Gb/s USB-C data ports with DP 1.4a and power out. One HDMI. Dell’s manual says 2.1a and Canadian listing says 2.1b.",
    "network": "Realtek RTL8127-CG 10GbE RJ45. ConnectX-7 with two 200 Gb/s QSFP ports. Optional AzureWave AW-EM637 Wi-Fi 7 and Bluetooth 5.4.",
    "chassis": "150 × 150 mm, height 45.5 mm at edges and 51 mm peak. Starting weight 1.31 kg.",
    "thermal": "System and adapter operate at 0–35 °C. System RH 10–90% noncondensing. Storage −40 to 65 °C for the system and −40 to 70 °C for the adapter.",
    "supply": "280 W USB-C, 78 × 162 × 23 mm. Dell lists 100–240 and 200–240 V AC, 50–60 Hz and separate 2 A and 4 A maxima without a clear pairing. Confirm the adapter label. DC modes include 48 or 36 V at 5.83 A, 28 V at 5.89 A, 20 V at 6.50 A and 15, 9 or 5 V at 3 A.",
    "cord": "Dell Canada lists a 1 m US E5 cord. Plug pinout, conductor gauge and cord rating unverified. Use the Dell-specified assembly. Do not assume generic USB-C cable compatibility.",
    "watts": 280,
    "dcV": 48,
    "dcA": 5.83,
    "acA": null,
    "notes": "FCM1253 covers both Pro Max and Pro Precision branding. DGX OS 7. DC figures describe the highest-voltage Dell mode. AC current is left unset because the input table is ambiguous.",
    "sources": [
      {
        "label": "Dell FCM1253 owner’s manual",
        "url": "https://dl.dell.com/content/manual509804-dell-pro-max-dell-pro-precision-with-gb10-fcm1253-owner-s-manual.pdf?language=en-us"
      },
      {
        "label": "Dell adapter modes",
        "url": "https://www.dell.com/support/manuals/en-us/dell-pro-max-fcm1253-micro/dell_pro_max_with_gb10_fcm1253_om/power-adapter?guid=guid-c8435fc6-5cb4-4688-93d5-082b3c0fabb0&lang=en-us"
      },
      {
        "label": "Dell Canada configuration",
        "url": "https://www.dell.com/en-ca/shop/desktop-computers/spd/dellpromaxwithgb10fcm1253/fcm1253_reg_01"
      },
      {
        "label": "NVIDIA GB10 reference",
        "url": "https://docs.nvidia.com/dgx/dgx-spark/hardware.html"
      }
    ]
  },
  {
    "id": "hp-zgx-g1n-128",
    "name": "HP ZGX Nano G1n AI Station · 128 GB",
    "platform": "gb10",
    "ram": 128,
    "lan": 10,
    "bw": 273,
    "cpu": "GB10 Grace Blackwell with 10 Arm Cortex-X925 and 10 Cortex-A725 cores. HP lists 16 MB L2, a 2,970-ball BGA and a Microchip embedded controller.",
    "gpu": "Blackwell GPU with fifth-generation Tensor and fourth-generation RT cores",
    "memory": "128 GB soldered unified LPDDR5x, 16 channels. HP lists 273 GB/s and both capacities as factory options.",
    "storage": "Single M.2 M-key Gen5 x4 slot. HP lists 2242 Gen4 x4 Opal NVMe drives of 2 and 4 TB and also reports testing a 1 TB drive. Confirm capacity on the actual SKU.",
    "io": "USB-C power in, three 20 Gb/s USB-C data ports with 30 W combined output and DP 1.4a up to 8K60. HDMI 2.1a up to 8K30.",
    "network": "Realtek RTL8127-CG 10GbE RJ45. ConnectX-7 with two QSFP ports for 200GbE. Region-dependent AzureWave AW-EM637 Wi-Fi 7 2×2 and Bluetooth 5.4.",
    "chassis": "150 × 150 × 51 mm or 54.5 mm tall with feet. Starts at 1.25 kg. Board 140 × 122.455 mm. No HP rack qualification.",
    "thermal": "Forced air. 5–30 °C and 8–85% RH noncondensing. Derate upper limit 1 °C per 305 m above 1,524 m. Nonoperating −30 to 60 °C. Max change 10 °C/h.",
    "supply": "HP CM5A0AA option, 240 W USB-C, 89% listed efficiency and active PFC. Rated 100–120 V AC at 3.1 A or 200–240 V at 1.56 A, 50–60 Hz. Operating range 90–264 V and 47–63 Hz. DC modes unverified.",
    "cord": "HP requires its supplied adapter. Regional plug, cable markings and individual cord ampacity unverified.",
    "watts": 240,
    "dcV": null,
    "dcA": null,
    "acA": 3.1,
    "notes": "DGX OS 7 on Ubuntu 24.04. HP’s 4 TB test at 115 V and 60 Hz measured 37.86 W short idle, 36.71 W long idle, 227.84 W busy maximum and 1.34 W off. The 1 TB configuration reached 226.27 W busy maximum.",
    "sources": [
      {
        "label": "HP QuickSpecs c09212373 v6, pp. 2–8",
        "url": "https://h20195.www2.hp.com/v2/getpdf.aspx/c09212373.pdf#page=2"
      },
      {
        "label": "HP input current and environment, p. 8",
        "url": "https://h20195.www2.hp.com/v2/getpdf.aspx/c09212373.pdf#page=8"
      }
    ]
  },
  {
    "id": "lenovo-pgx",
    "name": "Lenovo ThinkStation PGX",
    "platform": "gb10",
    "ram": 128,
    "lan": 10,
    "bw": 273,
    "cpu": "GB10 Grace Blackwell with 10 Arm Cortex-X925 and 10 Cortex-A725 cores",
    "gpu": "Blackwell GPU with fifth-generation Tensor and fourth-generation RT cores. One NVENC and one NVDEC engine.",
    "memory": "128 GB unified LPDDR5x on a 256-bit interface at 273 GB/s.",
    "storage": "1 TB or 4 TB M.2 NVMe self-encrypting SSD.",
    "io": "One USB-C PD 3.1 input plus three USB-C data ports at 20 Gb/s with DP 2.1. One HDMI. PSREF lists 2.1b FRL and Lenovo Press lists 2.1a. Confirm the unit revision.",
    "network": "One 10GbE RJ45 and two QSFP ports rated 200 Gb/s each on ConnectX-7. Wi-Fi 7 and Bluetooth 5.3.",
    "chassis": "150 × 150 × 50.5 mm. Approximately 1.2 kg.",
    "thermal": "Operating ambient, airflow and acoustic limits unverified in the cited specifications.",
    "supply": "240 W USB-C adapter. Power input uses USB PD 3.1. AC input current, DC output modes and efficiency unverified.",
    "cord": "Regional wall plug, AC cord rating, gauge and DC cable markings unverified. Lenovo lists cluster QSFP cables separately.",
    "watts": 240,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "NVIDIA DGX OS. Lenovo PSREF and Lenovo Press use different USB generation labels. Both specify 20 Gb/s. No assumption of 40 Gb/s throughput.",
    "sources": [
      {
        "label": "Lenovo PSREF",
        "url": "https://psref.lenovo.com/syspool/Sys/PDF/ThinkStation/ThinkStation_PGX/ThinkStation_PGX_Spec.html"
      },
      {
        "label": "Lenovo Press PGX guide",
        "url": "https://lenovopress.lenovo.com/lp2321-thinkstation-pgx"
      }
    ]
  },
  {
    "id": "msi-c931-128",
    "name": "MSI EdgeXpert MS-C931 · 128 GB",
    "platform": "gb10",
    "ram": 128,
    "lan": 10,
    "bw": 273,
    "cpu": "GB10 Grace Blackwell with 10 Arm Cortex-X925 and 10 Cortex-A725 cores",
    "gpu": "Blackwell GPU with fifth-generation Tensor and fourth-generation RT cores. FP4 sparse peak 1 PFLOP/s. One encoder and one decoder.",
    "memory": "128 GB unified LPDDR5x, 256-bit interface, 273 GB/s.",
    "storage": "1 TB or 4 TB self-encrypting M.2 NVMe SSD.",
    "io": "Four USB-C positions including power. Three 20 Gb/s data ports each supply up to 5 V at 3 A with a 30 W total cap. DP 1.4a over USB-C, HDMI 2.1 and Kensington lock.",
    "network": "10GbE RJ45, ConnectX-7 with 200 Gb/s QSFP connectivity for DAC or AOC cables, Wi-Fi 7 where permitted and Bluetooth 5.4.",
    "chassis": "151 × 151 × 52 mm. 1.2 kg. Horizontal placement.",
    "thermal": "Approximate operating range 0–35 °C. FanDock airflow, copper-nickel plated SSD vapour chamber and raised stacking feet. Keep ventilation clear.",
    "supply": "MS-C931 series manual lists a 240 W USB PD supply. Input 110–120 V AC at 3.5 A or 200–240 V AC at 2.5 A, 50/60 Hz. Output 48 V DC at 5 A.",
    "cord": "MSI specifies the shipped power cord and adapter only. Exact plug type, jacket gauge and individual cable rating unverified.",
    "watts": 240,
    "dcV": 48,
    "dcA": 5,
    "acA": 3.5,
    "notes": "DGX OS. Power ratings follow the MS-C931 series manual v1.0. Confirm them against the specific adapter revision, especially on later capacity variants. Input and DC ratings refer to separate sides of the supply.",
    "sources": [
      {
        "label": "MSI MS-C931 configuration table",
        "url": "https://ipc.msi.com/product_detail/EdgeXpert-MS-C931"
      },
      {
        "label": "MSI series manual, pp. 6–7 and safety notices",
        "url": "https://download-2.msi.com/archive/mnu_exe/ipc/C931v1.0_English.pdf#page=7"
      }
    ]
  },
  {
    "id": "gigabyte-atom-128",
    "name": "GIGABYTE AI TOP ATOM · 128 GB",
    "platform": "gb10",
    "ram": 128,
    "lan": 10,
    "bw": 273,
    "cpu": "GB10 Grace Blackwell with 10 Arm Cortex-X925 and 10 Cortex-A725 cores",
    "gpu": "NVIDIA Blackwell with fifth-generation Tensor cores.",
    "memory": "128 GB unified LPDDR5x, 256-bit interface, 273 GB/s.",
    "storage": "NVMe M.2 options include Gen5 4 TB or Gen4 1, 2 or 4 TB.",
    "io": "Rear USB-C PD input and three Gen 2×2 USB-C data ports up to 20 Gb/s. HDMI 2.1a with multichannel audio. Side Kensington Nano slot.",
    "network": "10GbE RJ45, two QSFP ports on ConnectX-7 for 200 Gb/s connectivity, Wi-Fi 7 and Bluetooth 5.4.",
    "chassis": "150 × 150 × 50.5 mm, listed 1 L. Regional specification gives 1.2 kg. Confirm revision before fitting a mount.",
    "thermal": "User manual specifies 5–35 °C operation.",
    "supply": "240 W adapter with USB-C PD input at the computer. AC input ratings, DC output modes and efficiency unverified.",
    "cord": "GIGABYTE supplies a country-dependent cord and specifies a grounded outlet. Exact prong arrangement, conductor gauge and cord current rating unverified.",
    "watts": 240,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "DGX OS on Ubuntu Linux. New Zealand comparison lists ATAGB10-9000 through -9005. Match region, RAM and SSD to the actual part number before applying a profile.",
    "sources": [
      {
        "label": "GIGABYTE six configurations, NZ",
        "url": "https://www.gigabyte.com/nz/AI-TOP-PC/GIGABYTE-AI-TOP-ATOM/sp"
      },
      {
        "label": "GIGABYTE ATOM manual rev. 1006",
        "url": "https://download.gigabyte.com/FileList/Manual/ai_top_pc_ai-top-atom_1006_e.pdf?v=dfc37b0fe55bb1b1b3466f625a9ee484#page=4"
      },
      {
        "label": "GIGABYTE Canada overview",
        "url": "https://www.gigabyte.com/ca/AI-TOP-PC/GIGABYTE-AI-TOP-ATOM"
      }
    ]
  },
  {
    "id": "acer-gn100-128",
    "name": "Acer Veriton GN100 · 128 GB",
    "platform": "gb10",
    "ram": 128,
    "lan": 10,
    "bw": 273,
    "cpu": "GB10 Grace Blackwell with 10 Arm Cortex-X925 and 10 Cortex-A725 cores.",
    "gpu": "NVIDIA Blackwell with fifth-generation Tensor cores. Rated peak up to 1 PFLOP/s at FP4.",
    "memory": "128 GB LPDDR5x, 8 × 16 GB per Canadian UD13 configuration. Acer lists 273 GB/s.",
    "storage": "VGN100-UD13 DT.R6LAA.003 Canada has 2 TB with one occupied M.2 socket. US UD12 lists 1 TB. Acer’s 4 TB example uses Gen5 NVMe.",
    "io": "Four USB-C positions, with one dedicated to 240 W DC input. Canadian listing specifies Gen 2×2 at 20 Gb/s. HDMI 2.1b and Kensington lock.",
    "network": "10GbE RJ45. ConnectX-7 QSFP for direct or switched cluster links. Acer lists Wi-Fi 7 and Bluetooth 5.1 or later.",
    "chassis": "150 × 150 × 50.5 mm. Launch specification gives less than 1.5 kg.",
    "thermal": "No operating ambient, fan curve or sustained thermal limit verified in the cited Acer documents.",
    "supply": "240 W USB-C supply. AC input ratings, DC voltage and current, efficiency and model number unverified.",
    "cord": "Acer specifies its supplied adapter. Wall plug designation, jacket rating, cord current and conductor gauge unverified.",
    "watts": 240,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "DGX OS. Do not count the power connection as a fourth free data port. Regional storage configurations differ.",
    "sources": [
      {
        "label": "Acer Canada VGN100-UD13",
        "url": "https://www.acer.com/ca-en/desktops-and-all-in-ones/veriton-workstations/veriton-gn100-ai-mini-workstation/pdp/DT.R6LAA.003"
      },
      {
        "label": "Acer US VGN100-UD12",
        "url": "https://www.acer.com/us-en/desktops-and-all-in-ones/veriton-workstations/veriton-gn100-ai-mini-workstation/pdp/DT.R6LAA.002"
      },
      {
        "label": "Acer Canada memory comparison",
        "url": "https://www.acer.com/ca-en/desktops-and-all-in-ones/veriton-workstations/veriton-gn100-ai-mini-workstation"
      },
      {
        "label": "Acer GN100 setup and power",
        "url": "https://community.acer.com/en/en/kb/articles/19556-getting-started-with-the-acer-veriton-gn100-ai-workstation"
      },
      {
        "label": "Acer product specifications",
        "url": "https://news.acer.com/acer-unveils-the-veriton-gn100-ai-mini-workstation-built-on-the-nvidia-gb10-superchip"
      },
      {
        "label": "NVIDIA GB10 reference",
        "url": "https://docs.nvidia.com/dgx/dgx-spark/hardware.html"
      }
    ]
  },
  {
    "id": "asus-gx10-64",
    "name": "ASUS Ascent GX10 · 64 GB",
    "ram": 64,
    "platform": "gb10",
    "lan": 10,
    "bw": 273,
    "cpu": "NVIDIA GB10 Grace Blackwell, 20 Arm cores (10 Cortex-X925 + 10 Cortex-A725). NVLink-C2C links CPU and GPU.",
    "gpu": "Integrated Blackwell, fifth-generation Tensor and fourth-generation RT cores. Peak 1 PFLOP at sparse FP4. One NVENC and one NVDEC.",
    "io": "3 USB-C 20 Gbit/s ports with DisplayPort 2.1, one USB-C PD 3.1 EPR input, HDMI 2.1, Kensington slot. USB output is 5 V × 3 A per port, 30 W total per manual.",
    "network": "10 GbE RJ45, separate ConnectX-7 rated 200 Gbit/s with QSFP (manual calls for a cable under 3 m), Wi-Fi 7 2×2, Bluetooth 5.4 LE.",
    "chassis": "150 × 150 × 51 mm, 1.48 kg. NVIDIA DGX OS.",
    "thermal": "Two fans with seven levels, five heat pipes and bottom intake. The family manual specifies 0–35 °C for system and adapter.",
    "supply": "ASUS rates the adapter at 240 W. The family manual specifies 100–240 V AC at 50–60 Hz and 48 V DC at 5 A. A separate ASUS port graphic lists 180 W input. Verify the shipped label and revision before relying on either limit.",
    "cord": "Power cord included. Regional plug, mains current, wire gauge and cord rating unverified. Use the supplied adapter. The 5 A figure describes the DC path.",
    "watts": 240,
    "dcV": 48,
    "dcA": 5,
    "acA": null,
    "sources": [
      {
        "label": "ASUS · 64 and 128 GB configuration table",
        "url": "https://www.asus.com/ca-en/business/resources/news/asus-ascent-gx10-64gb/"
      },
      {
        "label": "ASUS Canada · physical specifications",
        "url": "https://www.asus.com/ca-en/networking-iot-servers/desktop-ai-supercomputer/ultra-small-ai-supercomputers/asus-ascent-gx10/techspec/"
      },
      {
        "label": "ASUS · GX10 manual E26276",
        "url": "https://www.asus.com/networking-iot-servers/desktop-ai-supercomputer/ultra-small-ai-supercomputers/asus-ascent-gx10/helpdesk_manual?model2Name=ASUS-Ascent-GX10"
      },
      {
        "label": "GX10 manual transcription · USB, power and temperature",
        "url": "https://www.notice-facile.com/en/manual/755792/asus%2Bascent-gx10"
      },
      {
        "label": "ASUS · storage revisions and cooling",
        "url": "https://www.asus.com/us/business/resources/news/asus-ascent-gx10-personal-ai-supercomputer/"
      },
      {
        "label": "ASUS · Canadian I/O diagram",
        "url": "https://www.asus.com/ca-en/networking-iot-servers/desktop-ai-supercomputer/ultra-small-ai-supercomputers/asus-ascent-gx10/"
      }
    ],
    "memory": "64 GB coherent LPDDR5X-8533, 256-bit. Up to 273 GB/s in the ASUS family table.",
    "storage": "1 TB M.2 NVMe PCIe 4.0, one slot. ASUS does not support user SSD swaps.",
    "notes": "64 GB variant announced October 2026. The power and cooling details are family-level. Pairing two nodes requires distributed software."
  },
  {
    "id": "dell-fcm1253-64",
    "name": "Dell Pro Max / Pro Precision GB10 FCM1253 · 64 GB",
    "platform": "gb10",
    "ram": 64,
    "lan": 10,
    "bw": 273,
    "cpu": "GB10 Grace Blackwell with 10 Arm Cortex-X925 and 10 Cortex-A725 cores. Dell rates the processor at 140 W and lists 16 MB cache.",
    "gpu": "Integrated NVIDIA Blackwell. The GB10 reference lists 6,144 CUDA cores, Tensor generation 5 and RT generation 4.",
    "memory": "64 GB unified LPDDR5x at up to 8,533 MT/s. Dell quotes up to 273 GB/s.",
    "storage": "One M.2 slot. Canadian options include Gen4 x4 2230 TLC 1 TB, 2230 QLC 2 TB and 2242 TLC 4 TB with Opal encryption.",
    "io": "One USB-C power input plus three 20 Gb/s USB-C data ports with DP 1.4a and power out. One HDMI. Dell’s manual says 2.1a and Canadian listing says 2.1b.",
    "network": "Realtek RTL8127-CG 10GbE RJ45. ConnectX-7 with two 200 Gb/s QSFP ports. Optional AzureWave AW-EM637 Wi-Fi 7 and Bluetooth 5.4.",
    "chassis": "150 × 150 mm, height 45.5 mm at edges and 51 mm peak. Starting weight 1.31 kg.",
    "thermal": "System and adapter operate at 0–35 °C. System RH 10–90% noncondensing. Storage −40 to 65 °C for the system and −40 to 70 °C for the adapter.",
    "supply": "280 W USB-C, 78 × 162 × 23 mm. Dell lists 100–240 and 200–240 V AC, 50–60 Hz and separate 2 A and 4 A maxima without a clear pairing. Confirm the adapter label. DC modes include 48 or 36 V at 5.83 A, 28 V at 5.89 A, 20 V at 6.50 A and 15, 9 or 5 V at 3 A.",
    "cord": "Dell Canada lists a 1 m US E5 cord. Plug pinout, conductor gauge and cord rating unverified. Use the Dell-specified assembly. Do not assume generic USB-C cable compatibility.",
    "watts": 280,
    "dcV": 48,
    "dcA": 5.83,
    "acA": null,
    "notes": "FCM1253 covers both Pro Max and Pro Precision branding. DGX OS 7. DC figures describe the highest-voltage Dell mode. AC current is left unset because the input table is ambiguous.",
    "sources": [
      {
        "label": "Dell FCM1253 owner’s manual",
        "url": "https://dl.dell.com/content/manual509804-dell-pro-max-dell-pro-precision-with-gb10-fcm1253-owner-s-manual.pdf?language=en-us"
      },
      {
        "label": "Dell adapter modes",
        "url": "https://www.dell.com/support/manuals/en-us/dell-pro-max-fcm1253-micro/dell_pro_max_with_gb10_fcm1253_om/power-adapter?guid=guid-c8435fc6-5cb4-4688-93d5-082b3c0fabb0&lang=en-us"
      },
      {
        "label": "Dell Canada configuration",
        "url": "https://www.dell.com/en-ca/shop/desktop-computers/spd/dellpromaxwithgb10fcm1253/fcm1253_reg_01"
      },
      {
        "label": "NVIDIA GB10 reference",
        "url": "https://docs.nvidia.com/dgx/dgx-spark/hardware.html"
      }
    ]
  },
  {
    "id": "hp-zgx-g1n-64",
    "name": "HP ZGX Nano G1n AI Station · 64 GB",
    "platform": "gb10",
    "ram": 64,
    "lan": 10,
    "bw": 273,
    "cpu": "GB10 Grace Blackwell with 10 Arm Cortex-X925 and 10 Cortex-A725 cores. HP lists 16 MB L2, a 2,970-ball BGA and a Microchip embedded controller.",
    "gpu": "Blackwell GPU with fifth-generation Tensor and fourth-generation RT cores",
    "memory": "64 GB soldered unified LPDDR5x, 16 channels. HP lists 273 GB/s and both capacities as factory options.",
    "storage": "Single M.2 M-key Gen5 x4 slot. HP lists 2242 Gen4 x4 Opal NVMe drives of 2 and 4 TB and also reports testing a 1 TB drive. Confirm capacity on the actual SKU.",
    "io": "USB-C power in, three 20 Gb/s USB-C data ports with 30 W combined output and DP 1.4a up to 8K60. HDMI 2.1a up to 8K30.",
    "network": "Realtek RTL8127-CG 10GbE RJ45. ConnectX-7 with two QSFP ports for 200GbE. Region-dependent AzureWave AW-EM637 Wi-Fi 7 2×2 and Bluetooth 5.4.",
    "chassis": "150 × 150 × 51 mm or 54.5 mm tall with feet. Starts at 1.25 kg. Board 140 × 122.455 mm. No HP rack qualification.",
    "thermal": "Forced air. 5–30 °C and 8–85% RH noncondensing. Derate upper limit 1 °C per 305 m above 1,524 m. Nonoperating −30 to 60 °C. Max change 10 °C/h.",
    "supply": "HP CM5A0AA option, 240 W USB-C, 89% listed efficiency and active PFC. Rated 100–120 V AC at 3.1 A or 200–240 V at 1.56 A, 50–60 Hz. Operating range 90–264 V and 47–63 Hz. DC modes unverified.",
    "cord": "HP requires its supplied adapter. Regional plug, cable markings and individual cord ampacity unverified.",
    "watts": 240,
    "dcV": null,
    "dcA": null,
    "acA": 3.1,
    "notes": "DGX OS 7 on Ubuntu 24.04. HP QuickSpecs v6 includes this factory memory option. Its published energy tests used 128 GB, so no measured wall power is assigned here.",
    "sources": [
      {
        "label": "HP QuickSpecs c09212373 v6, pp. 2–8",
        "url": "https://h20195.www2.hp.com/v2/getpdf.aspx/c09212373.pdf#page=2"
      },
      {
        "label": "HP input current and environment, p. 8",
        "url": "https://h20195.www2.hp.com/v2/getpdf.aspx/c09212373.pdf#page=8"
      }
    ]
  },
  {
    "id": "msi-c931-64",
    "name": "MSI EdgeXpert MS-C931 · 64 GB",
    "platform": "gb10",
    "ram": 64,
    "lan": 10,
    "bw": 273,
    "cpu": "GB10 Grace Blackwell with 10 Arm Cortex-X925 and 10 Cortex-A725 cores",
    "gpu": "Blackwell GPU with fifth-generation Tensor and fourth-generation RT cores. FP4 sparse peak 1 PFLOP/s. One encoder and one decoder.",
    "memory": "64 GB unified LPDDR5x, 256-bit interface, 273 GB/s.",
    "storage": "2 TB M.2 NVMe SSD.",
    "io": "Four USB-C positions including power. Three 20 Gb/s data ports each supply up to 5 V at 3 A with a 30 W total cap. DP 1.4a over USB-C, HDMI 2.1 and Kensington lock.",
    "network": "10GbE RJ45, ConnectX-7 with 200 Gb/s QSFP connectivity for DAC or AOC cables, Wi-Fi 7 where permitted and Bluetooth 5.4.",
    "chassis": "151 × 151 × 52 mm. 1.2 kg. Horizontal placement.",
    "thermal": "Approximate operating range 0–35 °C. FanDock airflow, copper-nickel plated SSD vapour chamber and raised stacking feet. Keep ventilation clear.",
    "supply": "MS-C931 series manual lists a 240 W USB PD supply. Input 110–120 V AC at 3.5 A or 200–240 V AC at 2.5 A, 50/60 Hz. Output 48 V DC at 5 A.",
    "cord": "MSI specifies the shipped power cord and adapter only. Exact plug type, jacket gauge and individual cable rating unverified.",
    "watts": 240,
    "dcV": 48,
    "dcA": 5,
    "acA": 3.5,
    "notes": "DGX OS. Power ratings follow the MS-C931 series manual v1.0. Confirm them against the specific adapter revision, especially on later capacity variants. Input and DC ratings refer to separate sides of the supply.",
    "sources": [
      {
        "label": "MSI MS-C931 configuration table",
        "url": "https://ipc.msi.com/product_detail/EdgeXpert-MS-C931"
      },
      {
        "label": "MSI series manual, pp. 6–7 and safety notices",
        "url": "https://download-2.msi.com/archive/mnu_exe/ipc/C931v1.0_English.pdf#page=7"
      }
    ]
  },
  {
    "id": "gigabyte-atom-64",
    "name": "GIGABYTE AI TOP ATOM · 64 GB",
    "platform": "gb10",
    "ram": 64,
    "lan": 10,
    "bw": 273,
    "cpu": "GB10 Grace Blackwell with 10 Arm Cortex-X925 and 10 Cortex-A725 cores",
    "gpu": "NVIDIA Blackwell with fifth-generation Tensor cores.",
    "memory": "64 GB unified LPDDR5x, 256-bit interface, 273 GB/s.",
    "storage": "NVMe M.2 Gen4 options of 1 TB or 2 TB.",
    "io": "Rear USB-C PD input and three Gen 2×2 USB-C data ports up to 20 Gb/s. HDMI 2.1a with multichannel audio. Side Kensington Nano slot.",
    "network": "10GbE RJ45, two QSFP ports on ConnectX-7 for 200 Gb/s connectivity, Wi-Fi 7 and Bluetooth 5.4.",
    "chassis": "150 × 150 × 50.5 mm, listed 1 L. Regional specification gives 1.2 kg. Confirm revision before fitting a mount.",
    "thermal": "User manual specifies 5–35 °C operation.",
    "supply": "240 W adapter with USB-C PD input at the computer. AC input ratings, DC output modes and efficiency unverified.",
    "cord": "GIGABYTE supplies a country-dependent cord and specifies a grounded outlet. Exact prong arrangement, conductor gauge and cord current rating unverified.",
    "watts": 240,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "DGX OS on Ubuntu Linux. New Zealand comparison lists ATAGB10-9000 through -9005. Match region, RAM and SSD to the actual part number before applying a profile.",
    "sources": [
      {
        "label": "GIGABYTE six configurations, NZ",
        "url": "https://www.gigabyte.com/nz/AI-TOP-PC/GIGABYTE-AI-TOP-ATOM/sp"
      },
      {
        "label": "GIGABYTE ATOM manual rev. 1006",
        "url": "https://download.gigabyte.com/FileList/Manual/ai_top_pc_ai-top-atom_1006_e.pdf?v=dfc37b0fe55bb1b1b3466f625a9ee484#page=4"
      },
      {
        "label": "GIGABYTE Canada overview",
        "url": "https://www.gigabyte.com/ca/AI-TOP-PC/GIGABYTE-AI-TOP-ATOM"
      }
    ]
  },
  {
    "id": "acer-gn100-64",
    "name": "Acer Veriton GN100 · 64 GB",
    "platform": "gb10",
    "ram": 64,
    "lan": null,
    "bw": 273,
    "cpu": "GB10 Grace Blackwell with 10 Arm Cortex-X925 and 10 Cortex-A725 cores.",
    "gpu": "NVIDIA Blackwell with fifth-generation Tensor cores. Rated peak up to 1 PFLOP/s at FP4.",
    "memory": "64 GB unified GB10 memory, 273 GB/s per Acer’s single-unit comparison.",
    "storage": "Family supports up to 4 TB M.2 NVMe. Exact 64 GB package unverified.",
    "io": "Family documentation shows USB-C, HDMI and a lock slot. Confirm data port count and video revision for the 64 GB unit.",
    "network": "ConnectX-7 cluster links appear in Acer’s family overview. The 128 GB UD13 lists 10GbE. The specific 64 GB RJ45 rate is unverified.",
    "chassis": "Family launch dimensions 150 × 150 × 50.5 mm for the 128 GB system. The 64 GB chassis and weight are unverified.",
    "thermal": "No operating ambient, fan curve or sustained thermal limit verified in the cited Acer documents.",
    "supply": "Acer’s 128 GB setup example uses a 240 W USB-C adapter. The 64 GB adapter and its AC and DC ratings are unverified.",
    "cord": "Acer specifies its supplied adapter. Wall plug designation, jacket rating, cord current and conductor gauge unverified.",
    "watts": null,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "Acer Canada confirms 64 GB in its family comparison. Canadian part number, availability and shipped electrical details require SKU confirmation.",
    "sources": [
      {
        "label": "Acer Canada memory comparison",
        "url": "https://www.acer.com/ca-en/desktops-and-all-in-ones/veriton-workstations/veriton-gn100-ai-mini-workstation"
      },
      {
        "label": "Acer Canada 128 GB reference",
        "url": "https://www.acer.com/ca-en/desktops-and-all-in-ones/veriton-workstations/veriton-gn100-ai-mini-workstation/pdp/DT.R6LAA.003"
      },
      {
        "label": "Acer launch specifications",
        "url": "https://news.acer.com/acer-unveils-the-veriton-gn100-ai-mini-workstation-built-on-the-nvidia-gb10-superchip"
      },
      {
        "label": "Acer 128 GB reference setup",
        "url": "https://community.acer.com/en/en/kb/articles/19556-getting-started-with-the-acer-veriton-gn100-ai-workstation"
      },
      {
        "label": "NVIDIA GB10 reference",
        "url": "https://docs.nvidia.com/dgx/dgx-spark/hardware.html"
      }
    ]
  },
  {
    "id": "asus-gr1x-128",
    "name": "ASUS ProArt GR1X · 128 GB",
    "platform": "n1x",
    "ram": 128,
    "cpu": "NVIDIA RTX Spark N1X, 20 Grace Arm cores (10 Cortex-X925 + 10 Cortex-A725).",
    "gpu": "6,144-core Blackwell RTX, fifth-generation Tensor and fourth-generation RT cores. One ninth-generation encoder and one sixth-generation decoder.",
    "acA": null,
    "lan": 10,
    "bw": 300,
    "memory": "128 GB soldered LPDDR5X-9400, 256-bit. ASUS rates the peak at 300 GB/s. GPU allocation is adjustable.",
    "storage": "Two M.2 2280 NVMe slots, Gen5 ×4 and Gen4 ×4. Family options include 1 or 2 TB Gen4 and 4 TB Gen5.",
    "io": "4 USB-C Gen 2×2 ports including 3 with DisplayPort and one PD 3.1 EPR input, HDMI 2.1, Kensington slot. Manual lists USB output at 5 V × 3 A per port, 30 W total.",
    "network": "10 GbE RJ45, Wi-Fi 7 2×2, Bluetooth 5.4. No ConnectX-7 listed.",
    "chassis": "150 × 150 × 51 mm, 1.48 kg per spec sheet. Windows 11 on Arm.",
    "thermal": "140 W TDP. Two fans, seven control levels, four heat pipes and 57 fins. Manual specifies 0–35 °C ambient.",
    "supply": "240 W USB-C PD 3.1 EPR. Manual specifies 100–240 V AC at 50–60 Hz and 48 V DC at 5 A.",
    "cord": "AC cord included. Mains plug geometry, input amps, conductor gauge and AC cord rating unverified. DC current is separate.",
    "watts": 240,
    "dcV": 48,
    "dcA": 5,
    "notes": "The GR1X also comes in 64 GB. ASUS recommends reserving at least 16 GB for CPU use. Check the actual GPU allocation before planning.",
    "sources": [
      {
        "label": "ASUS · GR1X specifications",
        "url": "https://www.asus.com/displays-desktops/mini-pcs/proart-mini-pc-series/proart-gr1x-mini-pc/techspec/"
      },
      {
        "label": "ASUS support · memory and TDP",
        "url": "https://www.asus.com/support/faq/1057785/"
      },
      {
        "label": "ASUS · GR1X manual E29205",
        "url": "https://www.asus.com/ch-en/displays-desktops/mini-pcs/proart-mini-pc-series/proart-gr1x-mini-pc/helpdesk_manual?model2Name=ProArt-GR1X-Mini-PC"
      },
      {
        "label": "GR1X manual transcription · adapter and ports",
        "url": "https://manuals.plus/asus/proart-gr1x-mini-pc-manual"
      },
      {
        "label": "ASUS · cooling hardware",
        "url": "https://press.asus.com/news/press-releases/asus-announces-availability-proart-gr1x-rtx-spark-mini-pc/"
      },
      {
        "label": "NVIDIA · desktop and laptop N1X",
        "url": "https://www.nvidia.com/en-us/products/rtx-spark/specifications/"
      },
      {
        "label": "NVIDIA · CPU topology",
        "url": "https://docs.nvidia.com/rtx-spark/rtx-spark-porting-guide/1.0.0/porting/cpuspecific.html"
      }
    ]
  },
  {
    "id": "asus-proart-p14-n1x",
    "name": "ASUS ProArt P14 · H7407BA-DH93T-CA",
    "platform": "n1x",
    "ram": 128,
    "cpu": "NVIDIA RTX Spark N1X, 20 Grace Arm cores (10 Cortex-X925 + 10 Cortex-A725).",
    "gpu": "6,144-core Blackwell RTX, fifth-generation Tensor and fourth-generation RT cores. One ninth-generation encoder and one sixth-generation decoder. Laptop variant includes an NVIDIA NPU.",
    "acA": null,
    "lan": null,
    "bw": null,
    "memory": "128 GB unified LPDDR5X on board, 256-bit. SKU-specific bandwidth unverified.",
    "storage": "1 TB M.2 PCIe 4.0 NVMe installed. One M.2 2280 PCIe 5.0 ×4 slot.",
    "io": "3 USB4 Type-C 40 Gbit/s with display and PD, one USB-A 10 Gbit/s, HDMI 2.1 FRL, 3.5 mm audio, SD 4.0.",
    "network": "Tri-band Wi-Fi 7 2×2, Bluetooth 5.4. No onboard RJ45 listed.",
    "chassis": "310.7 × 218.9 × 13.9–15.9 mm, 1.48 kg. 14-inch 2880 × 1800 OLED touch at 120 Hz.",
    "thermal": "NVIDIA specifies a laptop TDP range of 45–80 W. ASUS describes heat pipes, inward airflow and fan stop at low loads. Actual sustained power is unverified.",
    "supply": "140 W USB-C adapter, 100–240 V AC at 50/60 Hz to 28 V DC at 5 A. 90 Wh four-cell 4S1P Li-ion battery.",
    "cord": "ASUS specifies a 240 W USB-C cable with the 140 W adapter. Regional mains plug, AC cord rating and AC input amps unverified.",
    "watts": 140,
    "dcV": 28,
    "dcA": 5,
    "notes": "Canadian 128 GB SKU 90NB16H3-M00JM0 runs Windows 11 Pro. Other configurations have different memory or core counts.",
    "sources": [
      {
        "label": "ASUS Canada · exact SKU table",
        "url": "https://www.asus.com/ca-en/news/asus-proart-p16-p14-rtx-spark-canada-2026/"
      },
      {
        "label": "ASUS Canada · P14 specifications",
        "url": "https://www.asus.com/ca-en/laptops/for-creators/proart/proart-p14-h7407/techspec/"
      },
      {
        "label": "ASUS Canada · P14 cooling",
        "url": "https://www.asus.com/ca-en/laptops/for-creators/proart/proart-p14-h7407/"
      },
      {
        "label": "NVIDIA · desktop and laptop N1X",
        "url": "https://www.nvidia.com/en-us/products/rtx-spark/specifications/"
      },
      {
        "label": "NVIDIA · CPU topology",
        "url": "https://docs.nvidia.com/rtx-spark/rtx-spark-porting-guide/1.0.0/porting/cpuspecific.html"
      }
    ]
  },
  {
    "id": "asus-proart-p16-n1x",
    "name": "ASUS ProArt P16 · H7607BA-DH93T-CA",
    "platform": "n1x",
    "ram": 128,
    "cpu": "NVIDIA RTX Spark N1X, 20 Grace Arm cores (10 Cortex-X925 + 10 Cortex-A725).",
    "gpu": "6,144-core Blackwell RTX, fifth-generation Tensor and fourth-generation RT cores. One ninth-generation encoder and one sixth-generation decoder. Laptop variant includes an NVIDIA NPU.",
    "acA": null,
    "lan": null,
    "bw": null,
    "memory": "128 GB unified LPDDR5X on board, 256-bit. SKU-specific bandwidth unverified.",
    "storage": "1 TB M.2 PCIe 4.0 NVMe installed. Two M.2 2280 PCIe 5.0 ×4 slots including the occupied slot.",
    "io": "3 USB4 Type-C 40 Gbit/s with display and PD, one USB-A 10 Gbit/s, HDMI 2.1 FRL, 3.5 mm audio, SD Express 7.0.",
    "network": "Tri-band Wi-Fi 7 2×2, Bluetooth 5.4. No onboard RJ45 listed.",
    "chassis": "354.1 × 243 × 12.9–15.9 mm, 1.77 kg. 16-inch 3840 × 2400 OLED touch at 120 Hz.",
    "thermal": "NVIDIA specifies a laptop TDP range of 45–80 W. ASUS describes heat pipes, inward airflow and fan stop at low loads. Actual sustained power is unverified.",
    "supply": "140 W USB-C adapter, 100–240 V AC at 50/60 Hz to 28 V DC at 5 A. 99.9 Wh four-cell 4S1P Li-ion battery.",
    "cord": "ASUS specifies a 240 W USB-C cable with the 140 W adapter. Regional mains plug, AC cord rating and AC input amps unverified.",
    "watts": 140,
    "dcV": 28,
    "dcA": 5,
    "notes": "Canadian 128 GB SKU 90NB16A1-M00UA0 runs Windows 11 Pro. Other configurations have different memory or core counts.",
    "sources": [
      {
        "label": "ASUS Canada · exact SKU table",
        "url": "https://www.asus.com/ca-en/news/asus-proart-p16-p14-rtx-spark-canada-2026/"
      },
      {
        "label": "ASUS Canada · P16 specifications",
        "url": "https://www.asus.com/ca-en/laptops/for-creators/proart/proart-p16-h7607/techspec/"
      },
      {
        "label": "ASUS Canada · P16 cooling",
        "url": "https://www.asus.com/ca-en/laptops/for-creators/proart/proart-p16-h7607/"
      },
      {
        "label": "NVIDIA · desktop and laptop N1X",
        "url": "https://www.nvidia.com/en-us/products/rtx-spark/specifications/"
      },
      {
        "label": "NVIDIA · CPU topology",
        "url": "https://docs.nvidia.com/rtx-spark/rtx-spark-porting-guide/1.0.0/porting/cpuspecific.html"
      }
    ]
  },
  {
    "id": "asus-proart-p14-n1x-us",
    "name": "ASUS ProArt P14 · H7407BA-XB99T (US)",
    "platform": "n1x",
    "ram": 128,
    "cpu": "NVIDIA RTX Spark N1X, 20 Grace Arm cores (10 Cortex-X925 + 10 Cortex-A725).",
    "gpu": "6,144-core Blackwell RTX, fifth-generation Tensor and fourth-generation RT cores. One ninth-generation encoder and one sixth-generation decoder. Laptop variant includes an NVIDIA NPU.",
    "acA": null,
    "lan": null,
    "bw": null,
    "memory": "128 GB unified LPDDR5X on board, 256-bit. SKU-specific bandwidth unverified.",
    "storage": "1 TB M.2 PCIe 4.0 NVMe installed. One M.2 2280 PCIe 5.0 ×4 slot.",
    "io": "3 USB4 Type-C 40 Gbit/s with display and PD, one USB-A 10 Gbit/s, HDMI 2.1 FRL, 3.5 mm audio, SD 4.0.",
    "network": "Tri-band Wi-Fi 7 2×2, Bluetooth 5.4. No onboard RJ45 listed.",
    "chassis": "310.7 × 218.9 × 13.9–15.9 mm, 1.48 kg. 14-inch 2880 × 1800 OLED touch at 120 Hz.",
    "thermal": "NVIDIA specifies a laptop TDP range of 45–80 W. ASUS describes heat pipes, inward airflow and fan stop at low loads. Actual sustained power is unverified.",
    "supply": "140 W USB-C adapter, 100–240 V AC at 50/60 Hz to 28 V DC at 5 A. 90 Wh four-cell 4S1P Li-ion battery.",
    "cord": "ASUS specifies a 240 W USB-C cable with the 140 W adapter. Regional mains plug, AC cord rating and AC input amps unverified.",
    "watts": 140,
    "dcV": 28,
    "dcA": 5,
    "notes": "US 128 GB configuration with a 1 TB SSD. HDMI and SD are listed in the US launch table but omitted from the web specifications.",
    "sources": [
      {
        "label": "ASUS US · exact configurations and I/O table",
        "url": "https://www.asus.com/us/news/proart-rtxspark-buynow/"
      },
      {
        "label": "ASUS US · P14 specifications",
        "url": "https://www.asus.com/us/laptops/for-creators/proart/proart-p14-h7407/techspec/"
      },
      {
        "label": "ASUS Canada · P14 cooling",
        "url": "https://www.asus.com/ca-en/laptops/for-creators/proart/proart-p14-h7407/"
      },
      {
        "label": "NVIDIA · desktop and laptop N1X",
        "url": "https://www.nvidia.com/en-us/products/rtx-spark/specifications/"
      },
      {
        "label": "NVIDIA · CPU topology",
        "url": "https://docs.nvidia.com/rtx-spark/rtx-spark-porting-guide/1.0.0/porting/cpuspecific.html"
      }
    ]
  },
  {
    "id": "asus-proart-p16-n1x-us",
    "name": "ASUS ProArt P16 · H7607BA-XP99T (US)",
    "platform": "n1x",
    "ram": 128,
    "cpu": "NVIDIA RTX Spark N1X, 20 Grace Arm cores (10 Cortex-X925 + 10 Cortex-A725).",
    "gpu": "6,144-core Blackwell RTX, fifth-generation Tensor and fourth-generation RT cores. One ninth-generation encoder and one sixth-generation decoder. Laptop variant includes an NVIDIA NPU.",
    "acA": null,
    "lan": null,
    "bw": null,
    "memory": "128 GB unified LPDDR5X on board, 256-bit. SKU-specific bandwidth unverified.",
    "storage": "2 TB M.2 PCIe 4.0 NVMe installed. Two M.2 2280 PCIe 5.0 ×4 slots including the occupied slot.",
    "io": "3 USB4 Type-C 40 Gbit/s with display and PD, one USB-A 10 Gbit/s, HDMI 2.1 FRL, 3.5 mm audio, SD Express 7.0.",
    "network": "Tri-band Wi-Fi 7 2×2, Bluetooth 5.4. No onboard RJ45 listed.",
    "chassis": "354.1 × 243 × 12.9–15.9 mm, 1.77 kg. 16-inch 3840 × 2400 OLED touch at 120 Hz.",
    "thermal": "NVIDIA specifies a laptop TDP range of 45–80 W. ASUS describes heat pipes, inward airflow and fan stop at low loads. Actual sustained power is unverified.",
    "supply": "140 W USB-C adapter, 100–240 V AC at 50/60 Hz to 28 V DC at 5 A. 99.9 Wh four-cell 4S1P Li-ion battery.",
    "cord": "ASUS specifies a 240 W USB-C cable with the 140 W adapter. Regional mains plug, AC cord rating and AC input amps unverified.",
    "watts": 140,
    "dcV": 28,
    "dcA": 5,
    "notes": "US 128 GB configuration with a 2 TB SSD. The Canadian H7607BA-DH93T-CA lists 1 TB. HDMI and SD Express are listed in the US launch table but omitted from the web specifications.",
    "sources": [
      {
        "label": "ASUS US · exact configurations and I/O table",
        "url": "https://www.asus.com/us/news/proart-rtxspark-buynow/"
      },
      {
        "label": "ASUS US · P16 specifications",
        "url": "https://www.asus.com/us/laptops/for-creators/proart/proart-p16-h7607/techspec/"
      },
      {
        "label": "ASUS Canada · P16 cooling",
        "url": "https://www.asus.com/ca-en/laptops/for-creators/proart/proart-p16-h7607/"
      },
      {
        "label": "NVIDIA · desktop and laptop N1X",
        "url": "https://www.nvidia.com/en-us/products/rtx-spark/specifications/"
      },
      {
        "label": "NVIDIA · CPU topology",
        "url": "https://docs.nvidia.com/rtx-spark/rtx-spark-porting-guide/1.0.0/porting/cpuspecific.html"
      }
    ]
  },
  {
    "id": "dell-dm1273",
    "name": "Dell Creator Edition Desktop DM1273",
    "platform": "n1x",
    "ram": 128,
    "lan": 10,
    "bw": null,
    "cpu": "RTX Spark N1X desktop, 20-core NVIDIA Grace CPU. Superchip TDP 140 W.",
    "gpu": "Blackwell RTX with 6,144 cores. Tensor generation 5 and RT generation 4. One generation 9 encoder and one generation 6 decoder. CUDA capability 12.1.",
    "memory": "128 GB unified LPDDR5X, 256-bit interface. No confirmed transfer rate in the cited desktop specifications.",
    "storage": "Canadian options include M.2 2230 1 TB TLC or 2 TB QLC and 2242 4 TB TLC NVMe Opal. The listed 2 TB drive uses Gen4 x4.",
    "io": "USB-C adapter input, three USB-C 3.2 data ports with DP 1.4a Alt Mode and power out, one HDMI 2.1a.",
    "network": "One 10GbE RJ45. Optional Wi-Fi 7 and Bluetooth 5. Dell lists no ConnectX-7 ports here.",
    "chassis": "150 × 150 mm, height 45.5 mm at edges and 51 mm peak. Weight 1.22–1.34 kg.",
    "thermal": "Operating ambient limits and cooling assembly unverified for DM1273.",
    "supply": "Dell lists a 280 W USB-C AC adapter. AC input ratings, DC modes and efficiency unverified for this chassis.",
    "cord": "Dell Canada lists a 1 m US E5 cord. Wall plug designation, conductor gauge and cord current rating unverified.",
    "watts": 280,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "Windows 11 Pro. This is an N1X desktop. Do not transfer FCM1253 adapter modes, firmware or GB10 clustering assumptions to it.",
    "sources": [
      {
        "label": "Dell Canada DM1273",
        "url": "https://www.dell.com/en-ca/shop/cty/spd/DellCreatorEditionDesktopDM1273"
      },
      {
        "label": "NVIDIA desktop RTX Spark specifications",
        "url": "https://www.nvidia.com/en-us/products/rtx-spark/specifications/"
      }
    ]
  },
  {
    "id": "msi-edgemesa-x",
    "name": "MSI EdgeMesa N AI+ · X-015IN",
    "platform": "n1x",
    "lan": 10,
    "bw": null,
    "cpu": "RTX Spark N1X, 20 Grace CPU cores. Desktop 140 W TDP. Windows 11.",
    "gpu": "Blackwell RTX 6,144 cores with fifth-generation Tensor cores and fourth-generation RT cores.",
    "memory": "128 GB LPDDR5X, eight 16 GB packages on a 256-bit interface. No user memory slots.",
    "storage": "4 TB NVMe M.2 2242 PCIe Gen5 ×4.",
    "io": "4 USB-C 20 Gbit/s, HDMI 2.1, RJ45. Kensington lock.",
    "network": "Realtek RTL8127-CG 10 GbE, AzureWave AW-EM637 Wi-Fi 7, Bluetooth 5.4.",
    "chassis": "152 × 147 × 53 mm, 1.32 kg.",
    "thermal": "Air cooling rated 140 W. Operating 0–35 °C, storage −20 to 60 °C.",
    "supply": "240 W external adapter. Input amps, DC profiles and rated voltage not established by the sheet.",
    "cord": "Regional cord ends and current markings unverified. The four data ports do not establish the power connector type.",
    "watts": 240,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "Country-specific configuration. Do not transfer the SSD interface or case dimensions across variants.",
    "sources": [
      {
        "label": "NVIDIA · N1X architecture",
        "url": "https://www.nvidia.com/en-us/products/rtx-spark/specifications/"
      },
      {
        "label": "MSI · X-015IN",
        "url": "https://storage-asset.msi.com/specSheet/in/edge-ai/EdgeMesa%20N%20AI%2B%20X-015IN-SN1X128GS4TX11PNGPA.pdf#page=2"
      }
    ],
    "ram": 128
  },
  {
    "id": "msi-edgemesa-xa",
    "name": "MSI EdgeMesa N AI+ · XA-041DE",
    "platform": "n1x",
    "lan": 10,
    "bw": null,
    "cpu": "RTX Spark N1X, 20 Grace CPU cores. Desktop 140 W TDP. Windows 11.",
    "gpu": "Blackwell RTX 6,144 cores with fifth-generation Tensor cores and fourth-generation RT cores.",
    "memory": "128 GB LPDDR5X, eight 16 GB packages on a 256-bit interface. No user memory slots.",
    "storage": "4 TB NVMe M.2 2280 PCIe Gen4 ×4.",
    "io": "4 USB-C 20 Gbit/s, HDMI 2.1, RJ45. Kensington lock.",
    "network": "Realtek RTL8127-CG 10 GbE, AzureWave AW-EM637 Wi-Fi 7, Bluetooth 5.4.",
    "chassis": "168 × 147 × 55 mm. See regional model sheet.",
    "thermal": "Air cooling rated 140 W. Operating 0–35 °C, storage −20 to 60 °C.",
    "supply": "240 W external adapter. Input amps, DC profiles and rated voltage not established by the sheet.",
    "cord": "Regional cord ends and current markings unverified. The four data ports do not establish the power connector type.",
    "watts": 240,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "Country-specific configuration. Do not transfer the SSD interface or case dimensions across variants.",
    "sources": [
      {
        "label": "NVIDIA · N1X architecture",
        "url": "https://www.nvidia.com/en-us/products/rtx-spark/specifications/"
      },
      {
        "label": "MSI · XA-041DE",
        "url": "https://storage-asset.msi.com/specSheet/de/edge-ai/EdgeMesa%20N%20AI%2B%20XA-041DE-SN1X128GS4TX11PNGPA.pdf#page=2"
      }
    ],
    "ram": 128
  },
  {
    "id": "yoga-9n",
    "name": "Lenovo Yoga Pro 9n · 83SR000GBM",
    "platform": "n1x",
    "lan": null,
    "bw": 300.8,
    "cpu": "NVIDIA RTX Spark N1X with 20 Grace cores. Windows on Arm.",
    "gpu": "Blackwell RTX 6,144 cores, fourth-generation RT and fifth-generation Tensor cores. NVIDIA NPU.",
    "memory": "128 GB LPDDR5X up to 9,400 MT/s × 256 bits. Calculated peak 300.8 GB/s. Verify the actual memory rate.",
    "storage": "2 TB PCIe 5.0 ×4 NVMe 2242. Two M.2 positions.",
    "io": "2 USB-A 10 Gbit/s, 2 USB4 Type-C 40 Gbit/s with DP 2.1 and PD, HDMI 2.1.",
    "network": "Wi-Fi 7 2×2 and Bluetooth 5.4. No onboard Ethernet.",
    "chassis": "347 × 242 × 16.7 mm. From 1.65 kg without touch or 1.75 kg with touch. 92.5 Wh.",
    "thermal": "NVIDIA gives the laptop chip a 45–80 W design range. OEM sustained limits unverified.",
    "supply": "140 W slim USB-C adapter, 100–240 V AC, 50–60 Hz. Lenovo lists 65–100 W PD for the ports. Verify the actual negotiated mode.",
    "cord": "Lenovo lists a three-pin adapter. Local plug, mains current and lead rating unverified.",
    "watts": 140,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "Applies to the 20-core 128 GB configuration only.",
    "sources": [
      {
        "label": "NVIDIA · N1X architecture",
        "url": "https://www.nvidia.com/en-us/products/rtx-spark/specifications/"
      },
      {
        "label": "Lenovo · exact configuration",
        "url": "https://psref.lenovo.com/Detail/2832?M=83SR000GBM"
      },
      {
        "label": "Lenovo · platform sheet",
        "url": "https://psref.lenovo.com/syspool/Sys/PDF/Yoga/Yoga_Pro_9_15N1X11/Yoga_Pro_9_15N1X11_Spec.pdf"
      }
    ],
    "ram": 128
  },
  {
    "id": "xps16-n1x",
    "name": "Dell XPS 16 Creator Edition · DX16263",
    "platform": "n1x",
    "lan": null,
    "bw": 300.8,
    "cpu": "NVIDIA RTX Spark N1X with 20 Grace cores. Windows on Arm.",
    "gpu": "Blackwell RTX 6,144 cores, fourth-generation RT and fifth-generation Tensor cores. NVIDIA NPU.",
    "memory": "128 GB LPDDR5X up to 9,400 MT/s × 256 bits. Calculated peak 300.8 GB/s. Verify the actual memory rate.",
    "storage": "2 TB M.2 2280 PCIe Gen5 ×4 TLC SED with DRAM.",
    "io": "3 USB4 Type-C with DP 2.1 and PD, HDMI 2.1b, SDXC and headset jack.",
    "network": "MediaTek Wi-Fi 7 with Bluetooth 6.0. No RJ45 listed.",
    "chassis": "352.58 × 237.97 × 17.81 mm. From 2.02 kg, 99 Wh battery.",
    "thermal": "NVIDIA gives the laptop chip a 45–80 W design range. OEM sustained limits unverified.",
    "supply": "USB-C power delivery. The Canadian 128 GB configuration sheet does not establish the adapter or mains current.",
    "cord": "Cable and regional plug specifications unverified for this configuration.",
    "watts": null,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "Applies to the 20-core 128 GB configuration only.",
    "sources": [
      {
        "label": "NVIDIA · N1X architecture",
        "url": "https://www.nvidia.com/en-us/products/rtx-spark/specifications/"
      },
      {
        "label": "Dell Canada · 128 GB configuration",
        "url": "https://www.dell.com/en-ca/shop/laptop-computers/spd/xps16dx16263/dx16263_fixed_14"
      }
    ],
    "ram": 128
  },
  {
    "id": "asus-flow-z13",
    "name": "ASUS ROG Flow Z13 · GZ302EA-XS99",
    "platform": "strix",
    "ram": 128,
    "bw": 256,
    "lan": null,
    "cpu": "AMD Ryzen AI Max+ 395, 16 Zen 5 cores and 32 threads, 3.0–5.1 GHz. 16 MB L2 + 64 MB L3. TSMC 4 nm.",
    "gpu": "Radeon 8060S, 40 graphics cores up to 2.9 GHz. XDNA NPU up to 50 TOPS.",
    "memory": "128 GB soldered LPDDR5X-8000. Theoretical 256 GB/s from 8,000 MT/s × 256 bits ÷ 8. Actual speed varies.",
    "network": "Tri-band Wi-Fi 7 2×2 and Bluetooth 5.4. No built-in RJ45 listed.",
    "watts": 200,
    "dcV": 20,
    "dcA": 10,
    "acA": null,
    "storage": "1 TB NVMe PCIe 4.0 SSD in one M.2 2230 slot.",
    "io": "Two 40 Gbit/s USB4 Type-C with display and PD, one 10 Gbit/s USB-A, 3.5 mm audio, HDMI 2.1, UHS-II microSD and XG Mobile GC34 support.",
    "chassis": "300 × 204 × 13–14.9 mm, 1.20 kg listed. 13.4-inch 2560 × 1600 touch at 180 Hz.",
    "thermal": "Stainless steel vapor chamber, liquid metal and dual Arc Flow fans. The chip supports 45–120 W cTDP. The device-specific sustained limit is unverified.",
    "supply": "200 W rectangular DC connector. Adapter rated 100–240 V AC at 50/60 Hz to 20 V DC at 10 A. 70 Wh four-cell 4S1P Li-ion battery. GZ302EA manual also lists 20 V × 5 A USB PD for selected models.",
    "cord": "Mains plug, conductor gauge, AC input amps and cord rating unverified. The 10 A rating applies to the DC lead. GZ302EA manual calls for a grounded wall outlet.",
    "notes": "US 128 GB model with Windows 11 Pro. Bundled charger varies by market. ASUS Canada also lists XS96 and XS98 with less memory.",
    "sources": [
      {
        "label": "ROG US · XS99 specifications",
        "url": "https://rog.asus.com/us/laptops/rog-flow/rog-flow-z13-2025/spec/"
      },
      {
        "label": "ROG · cooling and ports",
        "url": "https://rog.asus.com/laptops/rog-flow/rog-flow-z13-2025/"
      },
      {
        "label": "ROG Canada · regional configurations",
        "url": "https://rog.asus.com/ca-en/laptops/rog-flow/rog-flow-z13-2025/spec/"
      },
      {
        "label": "ASUS · GZ302EA manuals",
        "url": "https://www.asus.com/supportonly/gz302ea/helpdesk_manual/"
      },
      {
        "label": "GZ302EA manual transcription · adapter table",
        "url": "https://www.notice-facile.com/en/manual/3072843/asus%2Bgz302ea"
      },
      {
        "label": "AMD · Ryzen AI Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "asus-flow-z13-kjp",
    "name": "ASUS ROG Flow Z13-KJP · GZ302EAC-XS99",
    "platform": "strix",
    "ram": 128,
    "bw": 256,
    "lan": null,
    "cpu": "AMD Ryzen AI Max+ 395, 16 Zen 5 cores and 32 threads, 3.0–5.1 GHz. 16 MB L2 + 64 MB L3. TSMC 4 nm.",
    "gpu": "Radeon 8060S, 40 graphics cores up to 2.9 GHz. XDNA NPU up to 50 TOPS.",
    "memory": "128 GB soldered LPDDR5X-8000. Theoretical 256 GB/s from 8,000 MT/s × 256 bits ÷ 8. Actual speed varies.",
    "network": "Tri-band Wi-Fi 7 2×2 and Bluetooth 5.4. No built-in RJ45 listed.",
    "watts": 200,
    "dcV": 20,
    "dcA": 10,
    "acA": null,
    "storage": "1 TB NVMe PCIe 4.0 SSD in one M.2 2230 slot.",
    "io": "Two 40 Gbit/s USB4 Type-C with display and PD, one 10 Gbit/s USB-A, 3.5 mm audio, UHS-II microSD and XG Mobile GC34 support.",
    "chassis": "300 × 204 × 14.5–14.9 mm, 1.72 kg listed. 13.4-inch 2560 × 1600 touch at 180 Hz.",
    "thermal": "Vapor chamber and liquid metal. The chip supports 45–120 W cTDP. The device-specific sustained limit is unverified.",
    "supply": "200 W rectangular DC connector. Adapter rated 100–240 V AC at 50/60 Hz to 20 V DC at 10 A. 70 Wh four-cell 4S1P Li-ion battery.",
    "cord": "Mains plug, conductor gauge, AC input amps and cord rating unverified. The 10 A rating applies to the DC lead.",
    "notes": "US 128 GB model with Windows 11 Pro. Bundled charger varies by market.",
    "sources": [
      {
        "label": "ROG US · KJP specifications",
        "url": "https://rog.asus.com/us/laptops/rog-flow/rog-flow-z13-kjp/spec/"
      },
      {
        "label": "ROG Canada · KJP cooling",
        "url": "https://rog.asus.com/ca-en/laptops/rog-flow/rog-flow-z13-kjp/"
      },
      {
        "label": "AMD · Ryzen AI Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "asus-px13",
    "name": "ASUS ProArt PX13 · HN7306EA",
    "platform": "strix",
    "ram": 128,
    "bw": 256,
    "lan": null,
    "cpu": "AMD Ryzen AI Max+ 395, 16 Zen 5 cores and 32 threads, 3.0–5.1 GHz. 16 MB L2 + 64 MB L3. TSMC 4 nm.",
    "gpu": "Radeon 8060S, 40 graphics cores up to 2.9 GHz. XDNA NPU up to 50 TOPS.",
    "memory": "128 GB soldered LPDDR5X-8000. Theoretical 256 GB/s from 8,000 MT/s × 256 bits ÷ 8. Actual speed varies.",
    "network": "Tri-band Wi-Fi 7 2×2 and Bluetooth 5.4. No built-in RJ45 listed.",
    "watts": 200,
    "dcV": 20,
    "dcA": 10,
    "acA": null,
    "storage": "1 TB NVMe PCIe 4.0 listed in the family table. One M.2 2230 PCIe 4.0 ×4 slot.",
    "io": "Two 40 Gbit/s USB4 Type-C with display and PD, one 10 Gbit/s USB-A, 3.5 mm audio, HDMI 2.1 FRL, microSD 4.0, DC-in and XG Mobile GC34 support.",
    "chassis": "298.2 × 209.9 × 15.8–17.7 mm, 1.39 kg. Convertible 13.3-inch touchscreen.",
    "thermal": "ASUS advertises up to 85 W TDP. Dual fans and liquid metal. Actual power depends on the selected mode.",
    "supply": "200 W rectangular DC connector. Adapter rated 100–240 V AC at 50/60 Hz to 20 V DC at 10 A. 73 Wh four-cell 4S1P Li-ion battery.",
    "cord": "Mains plug, conductor gauge, AC input amps and cord rating unverified. The 10 A rating applies to the DC lead.",
    "notes": "Global HN7306EA configuration envelope. Verify the 395 processor and 128 GB option together on the actual SKU. The Canadian HN7306EA specification lists only 32 GB.",
    "sources": [
      {
        "label": "ASUS · HN7306EA global options",
        "url": "https://www.asus.com/laptops/for-creators/proart/proart-px13-hn7306/techspec/"
      },
      {
        "label": "ASUS · PX13 thermal and memory details",
        "url": "https://www.asus.com/ca-en/laptops/for-creators/proart/proart-px13-hn7306/"
      },
      {
        "label": "ASUS Canada · regional specifications",
        "url": "https://www.asus.com/ca-en/laptops/for-creators/proart/proart-px13-hn7306/techspec/"
      },
      {
        "label": "AMD · Ryzen AI Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "asus-px13-gopro",
    "name": "ASUS ProArt GoPro Edition PX13 · HN7306EAC",
    "platform": "strix",
    "ram": 128,
    "bw": 256,
    "lan": null,
    "cpu": "AMD Ryzen AI Max+ 395, 16 Zen 5 cores and 32 threads, 3.0–5.1 GHz. 16 MB L2 + 64 MB L3. TSMC 4 nm.",
    "gpu": "Radeon 8060S, 40 graphics cores up to 2.9 GHz. XDNA NPU up to 50 TOPS.",
    "memory": "128 GB soldered LPDDR5X-8000. Theoretical 256 GB/s from 8,000 MT/s × 256 bits ÷ 8. Actual speed varies.",
    "network": "Tri-band Wi-Fi 7 2×2 and Bluetooth 5.4. No built-in RJ45 listed.",
    "watts": 200,
    "dcV": 20,
    "dcA": 10,
    "acA": null,
    "storage": "1 TB NVMe PCIe 4.0. One M.2 2230 PCIe 4.0 ×4 slot.",
    "io": "Two 40 Gbit/s USB4 Type-C with display and PD, one 10 Gbit/s USB-A, 3.5 mm audio, HDMI 2.1 FRL, microSD 4.0, DC-in and XG Mobile GC34 support.",
    "chassis": "298.2 × 209.9 × 15.8–17.7 mm, 1.39 kg. Convertible 13.3-inch touchscreen.",
    "thermal": "ASUS advertises up to 85 W TDP. Sustained thermal limit unverified.",
    "supply": "200 W rectangular DC connector. Adapter rated 100–240 V AC at 50/60 Hz to 20 V DC at 10 A. 73 Wh four-cell 4S1P Li-ion battery.",
    "cord": "Mains plug, conductor gauge, AC input amps and cord rating unverified. The 10 A rating applies to the DC lead.",
    "notes": "Canadian 128 GB configuration, Windows 11 Home.",
    "sources": [
      {
        "label": "ASUS Canada · GoPro Edition specifications",
        "url": "https://www.asus.com/ca-en/laptops/for-creators/proart/proart-gopro-edition-px13-hn7306/techspec/"
      },
      {
        "label": "ASUS · GoPro Edition memory and thermal rating",
        "url": "https://www.asus.com/ca-en/laptops/for-creators/proart/proart-gopro-edition-px13-hn7306/"
      },
      {
        "label": "AMD · Ryzen AI Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "amd-halo",
    "name": "AMD Ryzen AI Halo · 395",
    "platform": "strix",
    "lan": 10,
    "bw": 256,
    "cpu": "Ryzen AI Max+ 395, 16 Zen 5 cores, 32 threads, 3.0 to 5.1 GHz, 16 MB L2, 64 MB L3, TSMC 4 nm.",
    "gpu": "Radeon 8060S, 40 RDNA 3.5 compute units, 2,900 MHz graphics clock. XDNA 2 NPU up to 50 TOPS.",
    "memory": "128 GB shared LPDDR5X at 8,000 MT/s, 256 GB/s. GPU-accessible amount depends on system configuration.",
    "storage": "2 TB self-encrypting M.2 SSD.",
    "io": "Three USB-C peripheral ports plus a USB-C power input, HDMI 2.1b.",
    "network": "10 GbE, Wi-Fi 7, Bluetooth 5.4.",
    "chassis": "150 × 150 × 45.4 mm, under 1.2 kg, CR2032 cell. Linux or Windows 11.",
    "thermal": "AMD specifies 120 W system configuration TDP and 5–35 °C ambient.",
    "supply": "LTT Labs sample includes a Delta ADP-240KB BA USB-C PD EPR supply up to 48 V / 5 A. The 240 W figure is the output ceiling of that sample.",
    "cord": "USB-C PD EPR. Regional wall plug, wire size, AC label current and cord rating unverified.",
    "watts": 240,
    "dcV": 48,
    "dcA": 5,
    "acA": null,
    "notes": "This is the 128 GB 395 developer platform. The separate PRO 495 Halo has a different memory configuration.",
    "sources": [
      {
        "label": "AMD · 395 system",
        "url": "https://www.amd.com/en/products/processors/desktops/ryzen/ryzen-ai-halo/ryzen-ai-max-plus-395.html"
      },
      {
        "label": "AMD · processor",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      },
      {
        "label": "AMD · safety",
        "url": "https://www.amd.com/content/dam/amd/en/documents/products/processors/ryzen/ai/halo/amd-ryzen-ai-halo-legal-guide.pdf"
      },
      {
        "label": "LTT Labs · adapter sample",
        "url": "https://www.lttlabs.com/articles/2026/07/06/amd-ryzen-ai-halo"
      }
    ],
    "ram": 128
  },
  {
    "id": "framework-desktop-395",
    "name": "Framework Desktop · Ryzen AI Max+ 395",
    "platform": "strix",
    "ram": 128,
    "lan": 5,
    "bw": 256,
    "cpu": "AMD Ryzen AI Max+ 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB soldered LPDDR5X-8000 on a 256-bit bus. Framework lists 96 GB VRAM equivalent on Windows and a higher configurable limit on Linux.",
    "storage": "Two M.2 2280 PCIe 4.0 ×4 NVMe sockets with heat spreaders, up to 8 TB each.",
    "io": "Two front expansion card bays. Rear 2× USB4-C, 2× USB-A, 2× DP 2.1, HDMI 2.1 and 3.5 mm combo. Internal PCIe ×4 slot is enclosed.",
    "network": "Realtek RTL8126 5 GbE, AMD RZ717 Wi-Fi 7.",
    "chassis": "96.8 × 205.5 × 226.1 mm, 3.1 kg. Mini-ITX 170 × 170 mm board.",
    "thermal": "120 W sustained processor setting, 140 W boost. The power supply uses a temperature-controlled Delta 40 mm fan and outside air duct.",
    "supply": "FSP Flex ATX FRAMBX0001, 400 W. 100–240 V AC, 50–60 Hz. Input maxima 8 A RMS at 115 V and 4 A at 230 V. Rail maxima +3.3 V 14 A, +5 V 16 A, +12 V 33 A, −12 V 0.3 A, +5 V standby 3 A. Combined output remains limited to 400 W.",
    "cord": "Canada, US and Mexico · 1.5 m cord, NEMA 5-15P plug and IEC C13 coupler to C14 inlet. ATX 24-pin and 8-pin internal outputs. Cord ampacity is unconfirmed.",
    "notes": "400 W applies to the documented desktop supply. A stand-alone Framework mainboard can have a different supply. The 256 GB/s figure is an ideal bus ceiling.",
    "watts": 400,
    "dcV": null,
    "dcA": null,
    "acA": 8,
    "sources": [
      {
        "label": "Desktop manual · system and power tables",
        "url": "https://downloads.frame.work/manuals/Framework-Online-User-Manual-Desktop.pdf"
      },
      {
        "label": "Framework · 300-series mainboard",
        "url": "https://frame.work/product_specs/framework-desktop-mainboard-amd-ryzen-ai-max-300-series/"
      },
      {
        "label": "Framework · FSP power supply design",
        "url": "https://frame.work/blog/framework-desktop-deep-dive-power-supply"
      },
      {
        "label": "AMD · Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "hp-z2-mini-g1a",
    "name": "HP Z2 Mini G1a · Ryzen AI Max+ PRO 395",
    "platform": "strix",
    "ram": 128,
    "lan": 2.5,
    "bw": 256,
    "cpu": "AMD Ryzen AI Max+ PRO 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB soldered LPDDR5X, 8 × 16 GB on a 256-bit bus at up to 8,000 MT/s. The 256 GB/s figure is a bus ceiling.",
    "storage": "Two M.2 2280 PCIe 4.0 ×4 SSDs. HP's 128 GB test configuration includes two 4 TB OPAL2 drives.",
    "io": "Front USB-A 10 Gb/s with charging up to 5 V at 2.1 A, USB-C 10 Gb/s with DP 2.1 and 15 W output. Rear 2× Thunderbolt 4, 2× mini DP 2.1 and 4× USB-A.",
    "network": "Integrated RTL8125BPH 2.5 GbE. Optional Flex I/O networking includes 10 GbE. MT7925 Wi-Fi 7 and Bluetooth 5.4 are optional.",
    "chassis": "85.5 × 168 × 200 mm (height × width × depth). Rack shelf fits up to five in 4U.",
    "thermal": "5–35 °C operation. Above 1,524 m, HP lowers the maximum by 1 °C per additional 305 m.",
    "supply": "Internal 300 W, spare N99216-001, active power factor correction. HP lists 92% efficiency and 100–120 or 220–240 V AC operating ranges. Rated input amps and rail limits unconfirmed.",
    "cord": "C13, 1.83 m spare. Canada · 18 AWG three-conductor SVT or equivalent, minimum 10 A cord set. HP lists grounded NEMA 5-15P for 125 V or 6-15P for 250 V. Optional 15 A C13–C14 rack lead is separate.",
    "notes": "HP QuickSpecs configuration 3 at 115 V AC measured 4.98 W Windows long idle, 5.54 W short idle, 128.85 W typical busy and 177.73 W maximum busy. These are HP test states. NAS and inference draw vary.",
    "watts": 300,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "sources": [
      {
        "label": "HP QuickSpecs c09133726 · configuration 3",
        "url": "https://h20195.www2.hp.com/v2/getpdf.aspx/c09133726.pdf"
      },
      {
        "label": "HP service guide · power supply and chapter 12",
        "url": "https://kaas.hpcloud.hp.com/pdf-public/pdf_12139365_en-US-1.pdf"
      },
      {
        "label": "AMD · Max+ PRO 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen-pro/ai-max-pro-300-series/amd-ryzen-ai-max-plus-pro-395.html"
      }
    ]
  },
  {
    "id": "hp-zbook-ultra-g1a",
    "name": "HP ZBook Ultra 14 G1a · Ryzen AI Max+ PRO 395",
    "platform": "strix",
    "ram": 128,
    "lan": null,
    "bw": null,
    "cpu": "AMD Ryzen AI Max+ PRO 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB soldered LPDDR5X. HP lists 8,533 MT/s memory while AMD specifies LPDDR5X-8000 support. Effective speed unconfirmed. HP lists a 32 GB default graphics buffer and options up to 96 GB.",
    "storage": "M.2 2280 PCIe 4.0 ×4 NVMe TLC, 512 GB to 4 TB options.",
    "io": "Two Thunderbolt 4 USB-C 40 Gb/s, USB-C and USB-A 10 Gb/s, HDMI 2.1, 3.5 mm combo. USB-C supports DisplayPort.",
    "network": "MediaTek MT7925 Wi-Fi 7, Bluetooth 5.4. No built-in RJ45 shown.",
    "chassis": "312.2 × 214.65 × 18.1 mm notebook. Internal four-cell 74.5 Wh battery.",
    "thermal": "Computer and Daisy II adapter rated 0–35 °C operating.",
    "supply": "Daisy II slim USB-C, 47–63 Hz, input limit 2.5 A at 90 V AC. Service guide lists 100–120 or 220–240 V AC. Output profiles 5 V/15 W, 9 V/27 W, 12 V/60 W, 15 V/75 W, 20 V/100 W and 28 V/140 W. Highest profile implies 5 A.",
    "cord": "1 m C5 cord to C6 inlet. Canada · 18 AWG three-conductor SVT/SJT or equivalent, minimum 10 A cord set. HP specifies grounded NEMA 5-15P at 125 V or 6-15P at 250 V. DC cable ends in USB-C.",
    "notes": "QuickSpecs lists an inconsistent DC input label alongside AC tests. Confirm the adapter nameplate. Rated 140 W is available through its top negotiated profile. The 90 V test point is not an operating recommendation.",
    "watts": 140,
    "dcV": 28,
    "dcA": null,
    "acA": 2.5,
    "sources": [
      {
        "label": "HP QuickSpecs c09119722 · Daisy II adapter",
        "url": "https://h20195.www2.hp.com/v2/getpdf.aspx/c09119722.pdf"
      },
      {
        "label": "HP service guide · cord and operating requirements",
        "url": "https://kaas.hpcloud.hp.com/pdf-public/pdf_11793263_en-US-1.pdf"
      },
      {
        "label": "AMD · Max+ PRO 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen-pro/ai-max-pro-300-series/amd-ryzen-ai-max-plus-pro-395.html"
      }
    ]
  },
  {
    "id": "minisforum-ms-s1-max",
    "name": "MINISFORUM MS-S1 MAX 395 · Max AI Compute Edition",
    "platform": "strix",
    "ram": 128,
    "lan": 10,
    "bw": 256,
    "cpu": "AMD Ryzen AI Max+ 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB LPDDR5X-8000 on a 256-bit bus. Ideal ceiling 256 GB/s.",
    "storage": "2 TB configuration. Two M.2 2280 NVMe PCIe 4.0 slots up to 8 TB each. One is ×4, the other ×1. RAID 0 and 1 supported.",
    "io": "Two USB4 40 Gb/s and two USB4 V2 80 Gb/s with 15 W PD output listed, HDMI 2.1 FRL, audio and an internal ×16 slot electrically wired for PCIe 4.0 ×4.",
    "network": "Two 10 GbE RJ45 ports, Realtek RTL8127. Wi-Fi 7 and Bluetooth 5.4.",
    "chassis": "222.1 × 206.3 × 77.1 mm, 2.8 kg. Supports 2U rack installation.",
    "thermal": "Six heat pipes, phase-change interface and dual turbine fans. Vendor specifies 3,600 RPM maximum CPU fan and 130 W sustained, 160 W peak settings.",
    "supply": "Internal 320 W maximum, 100–240 V AC at 50–60 Hz and 6 A. Manufacturer lists internal 12 V DC at 26.6 A.",
    "cord": "AC input on chassis. Plug pattern, cord gauge, length, coupler type and current rating are unconfirmed. The 26.6 A figure applies to internal DC.",
    "notes": "Use one 10 Gb/s lane for a single-link NAS estimate. SSD slot bandwidth differs. The 64 GB Local AI Pilot version is a separate configuration.",
    "watts": 320,
    "dcV": 12,
    "dcA": 26.6,
    "acA": 6,
    "sources": [
      {
        "label": "MINISFORUM Canada · 128 GB edition and electrical specs",
        "url": "https://store.minisforum.com/en-ca/products/minisforum-ms-s1-max-mini-pc"
      },
      {
        "label": "AMD · Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "beelink-gtr9-pro",
    "name": "Beelink GTR9 Pro · Ryzen AI Max+ 395",
    "platform": "strix",
    "ram": 128,
    "lan": 10,
    "bw": 256,
    "cpu": "AMD Ryzen AI Max+ 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB soldered LPDDR5X-8000 in eight 16 GB devices. Ideal 256-bit bus ceiling 256 GB/s.",
    "storage": "2 TB SSD SKU. Two M.2 2280 PCIe 4.0 ×4 sockets, each up to 8 TB.",
    "io": "Two USB4 40 Gb/s with DisplayPort, HDMI 2.1 and DP 2.1 for up to four displays.",
    "network": "Two 10 GbE ports. MediaTek MT7925 Wi-Fi 7 and Bluetooth 5.4.",
    "chassis": "180 × 180 × 90.8 mm excluding feet, 2.34 kg. Metal enclosure with aluminium frame.",
    "thermal": "Two fans, vapour chamber and 137 mm fins. Bottom intake and top exhaust. Vendor cites 120 W default and 140 W performance setting.",
    "supply": "230 W internal PSU. Specification table lists 100–240 V AC, 50–60 Hz and 2.5 A. Internal DC voltage and current unverified.",
    "cord": "Regional selection is offered. Plug standard, IEC coupler, conductor size and ampacity unconfirmed.",
    "notes": "The 140 W performance setting describes the processor configuration. It does not establish wall draw.",
    "watts": 230,
    "dcV": null,
    "dcA": null,
    "acA": 2.5,
    "sources": [
      {
        "label": "Beelink · GTR9 Pro specifications",
        "url": "https://www.bee-link.com/products/beelink-gtr9-pro-amd-ryzen-ai-max-395"
      },
      {
        "label": "AMD · Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "gmktec-evo-x2",
    "name": "GMKtec EVO-X2 · 128 GB / 2 TB",
    "platform": "strix",
    "ram": 128,
    "lan": 2.5,
    "bw": 256,
    "cpu": "AMD Ryzen AI Max+ 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB onboard LPDDR5X-8000. A 256-bit bus at 8,000 MT/s gives a theoretical 256 GB/s.",
    "storage": "2 TB variant. Two M.2 2280 NVMe slots, PCIe 4.0 ×4. GMKtec lists up to 8 TB per slot in its specifications.",
    "io": "Two USB4-C, three USB-A Gen 2, two USB-A 2.0, SD 4.0, HDMI 2.1, DP 1.4 HBR3, two 3.5 mm audio jacks.",
    "network": "One RTL8125BG 2.5 GbE RJ45, Wi-Fi 7 RZ717/MT7925 and Bluetooth 5.4.",
    "chassis": "193 × 185.8 × 77 mm, metal and plastic enclosure.",
    "thermal": "Three heat pipes with two CPU fans. Vendor specifies 120 W continuous processor setting with a 140 W peak.",
    "supply": "External charger, 100–240 V AC at 50/60 Hz, 4.0 A. Output 19.5 V DC at 11.8 A, approximately 230.1 W according to GMKtec.",
    "cord": "5525 DC input. Regional plug options exist. Mains plug standard and both cable ratings unconfirmed.",
    "notes": "Manufacturer copy elsewhere lists a different total storage ceiling. Check the exact SSD and firmware support before planning expansion.",
    "watts": 230.1,
    "dcV": 19.5,
    "dcA": 11.8,
    "acA": 4,
    "sources": [
      {
        "label": "GMKtec · EVO-X2 electrical and I/O specifications",
        "url": "https://www.gmktec.com/products/amd-ryzen%E2%84%A2-ai-max-395-evo-x2-ai-mini-pc"
      },
      {
        "label": "AMD · Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "gmktec-evo-x3",
    "name": "GMKtec EVO-X3 · Ryzen AI Max+ 395",
    "platform": "strix",
    "ram": 128,
    "lan": 2.5,
    "bw": 256,
    "cpu": "AMD Ryzen AI Max+ 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB onboard LPDDR5X-8000, up to 96 GB for graphics. The 256 GB/s bus ceiling assumes 8,000 MT/s at 256 bits.",
    "storage": "2 TB or 4 TB. Two M.2 2280 PCIe 4.0 ×4 slots, up to 8 TB each.",
    "io": "PCIe 4.0 ×4 OCuLink, HDMI 2.1, USB4-C 40 Gb/s with video, three USB-A at 10, 5 and 0.48 Gb/s and 3.5 mm combo.",
    "network": "One RTL8125BG 2.5 GbE RJ45, RZ717 Wi-Fi 7 and Bluetooth 5.4.",
    "chassis": "353 × 186 × 41 mm without stand, about 2.3 kg, CNC metal.",
    "thermal": "Three fans and three heat pipes. Advertised modes 54 W silent, 85 W balanced and 140 W peak performance.",
    "supply": "Rear DC input specified at 19.5 V and 11.8 A. Their product is 230.1 W. Adapter AC input and independent PSU nameplate wattage unconfirmed.",
    "cord": "5.5 × 2.5 mm DC inlet. Wall plug and cable ratings unconfirmed.",
    "notes": "X2 and X3 list similar DC values. The X3 AC-side rating is left unfilled because an adapter match is unverified.",
    "watts": null,
    "dcV": 19.5,
    "dcA": 11.8,
    "acA": null,
    "sources": [
      {
        "label": "GMKtec · EVO-X3 port map and DC input",
        "url": "https://www.gmktec.com/products/gmktec-evo-x3-ai-mini-pc-amd-ryzen-ai-max-395"
      },
      {
        "label": "AMD · Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "corsair-ai-300",
    "name": "CORSAIR AI Workstation 300 · CS-9080002-NA",
    "platform": "strix",
    "ram": 128,
    "lan": 2.5,
    "bw": 256,
    "cpu": "AMD Ryzen AI Max+ 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB onboard LPDDR5X-8000, up to 96 GB for graphics. The 256 GB/s bus ceiling assumes 8,000 MT/s at 256 bits.",
    "storage": "1 TB M.2 NVMe SSD on CS-9080002-NA.",
    "io": "Front USB4-C, two USB-A Gen 2, headphone/microphone combo, SD 4.0 and performance switch. Rear USB4-C, two USB-A 2.0 and one USB-A 3.2.",
    "network": "2.5 GbE, Wi-Fi 6E and Bluetooth 5.2 on the cited Canadian SKU.",
    "chassis": "Small form factor. CORSAIR lists a mass of about 4 kg and case dimensions as 248.5 × 188.4 × 97.5 with no unit shown. Confirm fit from a drawing.",
    "thermal": "Dual-fan air cooling. Continuous package power and operating temperature unconfirmed.",
    "supply": "Internal 300 W Flex ATX. Per-rail ratings, AC input voltage, frequency and maximum current unconfirmed.",
    "cord": "The plug, inlet, cord gauge, length and permitted current are unconfirmed for this SKU.",
    "notes": "This SKU has the Max+ 395 and 1 TB storage. Other AI Workstation 300 variants differ in processor, memory or SSD.",
    "watts": 300,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "sources": [
      {
        "label": "CORSAIR Canada · CS-9080002-NA",
        "url": "https://www.corsair.com/ca/en/p/gaming-computers/cs-9080002-na/corsair-ai-workstation-300-amd-ryzen-ai-max-395-processor-amd-radeon-8060s-igpu-up-to-96gb-vram-128gb-lpddr5x-memory-1tb-m2-ssd-win11-home-cs-9080002-na"
      },
      {
        "label": "CORSAIR Canada · French SKU table",
        "url": "https://www.corsair.com/ca/fr/p/gaming-computers/cs-9080002-na/corsair-ai-workstation-300-amd-ryzen-ai-max-395-processor-amd-radeon-8060s-igpu-up-to-96gb-vram-128gb-lpddr5x-memory-1tb-m2-ssd-win11-home-cs-9080002-na"
      },
      {
        "label": "AMD · Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "msi-pro-max-edge-ai",
    "name": "MSI PRO MAX EDGE AI+ 11M · Ryzen AI Max+ 395",
    "platform": "strix",
    "ram": 128,
    "lan": 2.5,
    "bw": 256,
    "cpu": "AMD Ryzen AI Max+ 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB onboard LPDDR5X-8000, up to 96 GB for graphics. The 256 GB/s bus ceiling assumes 8,000 MT/s at 256 bits.",
    "storage": "Two M.2 NVMe PCIe 4.0 ×4 sockets. Verify installed SSD capacity per SKU.",
    "io": "Two USB4-C 40 Gb/s with 15 W PD output listed, three USB-A 10 Gb/s, two USB-A 2.0, HDMI 2.1, DP 1.4, card reader and audio.",
    "network": "One RJ45 using RTL8125B 2.5 GbE controller, AMD RZ717 Wi-Fi 7 and Bluetooth 5.4.",
    "chassis": "4 L aluminium desktop, MSI Canada quotes 3.07 kg net. Check the case drawing for fit.",
    "thermal": "Three fans and air cooling. MSI lists 0–35 °C, 22 dB idle and 40 dB full load.",
    "supply": "Integrated 300 W Flex ATX 12VO. Input voltage, maximum current and rail limits unconfirmed.",
    "cord": "The plug, inlet, cord gauge, length and permitted current are unconfirmed for this SKU.",
    "notes": "The PRO MAX EDGE AI+ uses AMD silicon. The MSI EdgeXpert product line uses different hardware.",
    "watts": 300,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "sources": [
      {
        "label": "MSI Canada · PRO MAX EDGE AI+ 11M",
        "url": "https://ca.msi.com/Edge-AI-PC/PRO-MAX-EDGE-AI-Plus/Specification"
      },
      {
        "label": "MSI · memory, cooling and port layout",
        "url": "https://www.msi.com/Edge-AI-PC/PRO-MAX-EDGE-AI-Plus/Overview"
      },
      {
        "label": "Realtek · 8125B controller family",
        "url": "https://www.realtek.com/Product/Index?cate_id=786&id=3962"
      },
      {
        "label": "AMD · Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "zotac-magnus-eamax395c",
    "name": "ZOTAC ZBOX MAGNUS EAMAX395C · Windows edition",
    "platform": "strix",
    "ram": 128,
    "lan": 2.5,
    "bw": 256,
    "cpu": "AMD Ryzen AI Max+ 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB onboard LPDDR5X-8000, up to 96 GB for graphics. The 256 GB/s bus ceiling assumes 8,000 MT/s at 256 bits.",
    "storage": "1 TB NVMe installed, two M.2 PCIe 4.0 ×4 sockets accepting 2242 or 2280 drives.",
    "io": "Front USB4-C 40 Gb/s and USB-A 10 Gb/s, four rear USB-A 5 Gb/s, two HDMI and two DP 1.4, analog audio. Up to four displays.",
    "network": "Two 2.5 GbE ports. Wi-Fi 7 with dual antenna connectors, Bluetooth 5.4.",
    "chassis": "210 × 203 × 62.2 mm. Wall mounting brackets listed.",
    "thermal": "Operating temperature and sustained processor power unconfirmed for the Windows edition.",
    "supply": "Rear power connector listed. Supply wattage, AC input and DC rails unconfirmed in the Windows brochure.",
    "cord": "ZOTAC states cord type and quantity vary by region. Plug and current rating unverified.",
    "notes": "Applies to the 128 GB, 1 TB Windows version. Barebone bundles differ.",
    "watts": null,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "sources": [
      {
        "label": "ZOTAC · EAMAX395C Windows brochure",
        "url": "https://www.zotac.com/download/mediadrivers/External/MiniPC/E-Series/EAMAX395C/Brochure/ZBOX-EAMAX395C-windows-brochure.pdf"
      },
      {
        "label": "AMD · Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "acemagic-f9a-395",
    "name": "ACEMAGIC F9A 395 · 128 GB / 2 TB",
    "platform": "strix",
    "ram": 128,
    "lan": 2.5,
    "bw": 256,
    "cpu": "AMD Ryzen AI Max+ 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB onboard LPDDR5X-8000, up to 96 GB for graphics. The 256 GB/s bus ceiling assumes 8,000 MT/s at 256 bits.",
    "storage": "2 TB SSD, two M.2 2280 PCIe 4.0 ×4 NVMe sockets up to 8 TB total. SATA M.2 unsupported.",
    "io": "OCuLink PCIe 4.0 ×4, two USB4-C 40 Gb/s, three 10 Gb/s and one USB 2.0 Type-A, HDMI 2.1, DP 2.1, SD and two analog jacks.",
    "network": "Two 2.5 GbE RJ45, Wi-Fi 7 and Bluetooth 5.4.",
    "chassis": "158.5 × 158.5 × 81.5 mm aluminium unibody, about 1.4 kg.",
    "thermal": "Five copper heat pipes and copper base, turbine fan and phase-change interface.",
    "supply": "Manufacturer lists a 230 W class external supply with 19.5 V DC at 11.8 A. AC input ratings unconfirmed.",
    "cord": "5.5 × 2.5 mm DC connector. Mains plug and cable current limits unconfirmed.",
    "notes": "US 395 configuration. Separate F9A PRO 495 models have different memory capacities. Local availability unverified.",
    "watts": 230,
    "dcV": 19.5,
    "dcA": 11.8,
    "acA": null,
    "sources": [
      {
        "label": "ACEMAGIC · F9A 395 DC connector and I/O",
        "url": "https://acemagic.com/products/acemagic-f9a-395-minipc"
      },
      {
        "label": "ACEMAGIC · F9A and M1A 395 comparison",
        "url": "https://acemagic.com/blogs/about-ace-mini-pc/f9a-395-vs-m1a-pro-395-mini-pc"
      },
      {
        "label": "AMD · Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "acemagic-m1a-395",
    "name": "ACEMAGIC M1A PRO+ 395 · 128 GB / 2 TB",
    "platform": "strix",
    "ram": 128,
    "lan": 2.5,
    "bw": 256,
    "cpu": "AMD Ryzen AI Max+ 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB onboard LPDDR5X-8000, up to 96 GB for graphics. The 256 GB/s bus ceiling assumes 8,000 MT/s at 256 bits.",
    "storage": "2 TB SSD, three M.2 2280 PCIe 4.0 ×4 NVMe sockets, up to 12 TB total. SATA M.2 unsupported.",
    "io": "One USB4-C 40 Gb/s, two USB-A 10 Gb/s, four USB-A 5 Gb/s, two HDMI 2.1, DP 2.0, SD and two 3.5 mm jacks.",
    "network": "Two 2.5 GbE ports. Wi-Fi 7 and Bluetooth 5.4.",
    "chassis": "166.7 × 166.9 × 160.9 mm cube, about 2 kg.",
    "thermal": "Three fans and heat pipes. Physical dial selects silent, balanced or performance operation.",
    "supply": "Manufacturer specifies a 300 W class adapter with 19 V DC at 15.79 A. AC voltage, frequency and input amps unconfirmed.",
    "cord": "5.5 × 2.5 mm DC jack. Plug geometry and current limits on the mains side unverified.",
    "notes": "US Ryzen configuration only. Intel M1A systems have different specifications. No external OCuLink socket on this 395 variant.",
    "watts": 300,
    "dcV": 19,
    "dcA": 15.79,
    "acA": null,
    "sources": [
      {
        "label": "ACEMAGIC · M1A AMD model technical table",
        "url": "https://acemagic.com/products/m1a-395"
      },
      {
        "label": "ACEMAGIC · F9A and M1A 395 comparison",
        "url": "https://acemagic.com/blogs/about-ace-mini-pc/f9a-395-vs-m1a-pro-395-mini-pc"
      },
      {
        "label": "AMD · Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "bosgame-m5",
    "name": "BOSGAME M5 · Ryzen AI Max+ 395",
    "platform": "strix",
    "ram": 128,
    "lan": 2.5,
    "bw": 256,
    "cpu": "AMD Ryzen AI Max+ 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB onboard LPDDR5X-8000. The theoretical 256 GB/s ceiling assumes 8,000 MT/s at 256 bits.",
    "storage": "2 TB M.2 2280 PCIe 4.0 ×4 NVMe configuration. Two M.2 PCIe 4.0 sockets.",
    "io": "Two USB4-C, three USB 3.2 Gen 2, two USB 2.0, SD 4.0 reader.",
    "network": "2.5 GbE, Wi-Fi 7 and Bluetooth 5.4.",
    "chassis": "Desktop mini PC. External dimensions and mass unconfirmed in the cited references.",
    "thermal": "Manufacturer describes three internal fans. Sustained power and ambient limits unconfirmed.",
    "supply": "No confirmed adapter wattage, AC voltage, input amps or DC rating for this exact M5 configuration.",
    "cord": "Cable connector size, wall plug type and cord ratings unconfirmed.",
    "notes": "128 GB / 2 TB M5 configuration. Other capacities and the M5 Max do not establish this unit’s power requirements.",
    "watts": null,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "sources": [
      {
        "label": "BOSGAME · M5 395 specifications",
        "url": "https://www.bosgamepc.com/products/bosgame-m5-ai-mini-desktop-ryzen-ai-max-395"
      },
      {
        "label": "BOSGAME · M5 cooling details",
        "url": "https://www.bosgamepc.com/blogs/coming-soon/bosgame-m5---amd-ryzen%E2%84%A2-ai-max-395-ai-pc"
      },
      {
        "label": "AMD · Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "geekom-a9-mega-395",
    "name": "GEEKOM A9 Mega · GMA9MEGAAIMAX+395-HY1282-EU",
    "platform": "strix",
    "ram": 128,
    "lan": 2.5,
    "bw": null,
    "cpu": "AMD Ryzen AI Max+ 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "128 GB shared memory. GEEKOM specifies up to 96 GB configurable in BIOS for graphics. Exact installed memory rate unverified.",
    "storage": "2 TB installed. Two M.2 2280 PCIe 4.0 ×4 slots with up to 4 TB per drive.",
    "io": "Two USB4-C 40 Gb/s, two Gen 2 USB-C, three Gen 2 USB-A, USB 2.0, SD 4.0, two HDMI 2.1, audio and fingerprint button.",
    "network": "French SKU table assigns two 2.5 GbE RJ45 ports to the 395. Wi-Fi 7, Bluetooth 5.4.",
    "chassis": "171 × 171 × 70.9 mm, 1.9 kg including adapter.",
    "thermal": "IceBlast 5.0 with two fans and a vapour chamber. Sustained package-power limit unconfirmed.",
    "supply": "DC input from external adapter. Connector voltage, current and adapter rating unconfirmed.",
    "cord": "EU SKU. Mains plug, device connector, cable length and current limits unverified.",
    "notes": "GEEKOM’s general I/O list also says 10 GbE. Use the SKU-specific row and confirm actual link speed locally. Regional models may differ.",
    "watts": null,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "sources": [
      {
        "label": "GEEKOM · French configurations and Ethernet",
        "url": "https://help.geekompc.com/hc/en-us/articles/18581662092431-A9-Mega-Mini-PC-With-AMD-Ryzen-AI-Max-395-Or-388-France-Specifications-Pricing-and-Availability"
      },
      {
        "label": "GEEKOM · graphics memory FAQ",
        "url": "https://help.geekompc.com/hc/en-us/articles/15630607012879-Usage-Issues-FAQ"
      },
      {
        "label": "GEEKOM · A9 Mega family cooling and ports",
        "url": "https://www.geekompc.com/geekom-a9-mega-ai-mini-pc/"
      },
      {
        "label": "AMD · Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "gpd-win-5-395",
    "name": "GPD WIN 5 · 128 GB launch configuration",
    "platform": "strix",
    "ram": 128,
    "lan": null,
    "bw": 256,
    "cpu": "AMD Ryzen AI Max+ 395 · 16 Zen 5 cores, 32 threads · 3.0 to 5.1 GHz · 16 MB L2, 64 MB L3 · three 4 nm dies",
    "gpu": "Radeon 8060S · 40 compute units, up to 2.9 GHz · separate NPU up to 50 TOPS",
    "memory": "GPD announced a 128 GB LPDDR5X-8000 configuration. The ideal 256 GB/s bus limit assumes a 256-bit interface.",
    "storage": "Up to 4 TB SSD announced, with a separate proprietary BIWIN Mini SSD slot on the WIN 5 platform.",
    "io": "USB4 40 Gb/s supports DisplayPort 2.1. Mini SSD slot, 3.5 mm audio, external battery connection and dedicated DC input.",
    "network": "Wi-Fi 6E. No built-in RJ45 identified in the handheld specifications.",
    "chassis": "267 × 111.6 × 24.21 mm. GPD lists 590 g handheld body weight, separate 80 Wh battery.",
    "thermal": "Two fans and four heat pipes. Sustained power depends on the operating mode and source.",
    "supply": "Main adapter 100–240 V AC, 50/60 Hz. Dedicated 180 W DC connection rated 20 V at 9 A continuous. Separate USB4 PD input up to 100 W at 20 V and 5 A.",
    "cord": "The dedicated 9 A DC path and the USB-C PD path have different limits. Exact mains plug, cord gauge and AC current rating are unconfirmed.",
    "notes": "Launch and product catalogue list 128 GB. Other GPD listings show 32 and 64 GB. Verify the actual installed size and bundle. Current availability of the 128 GB variant is unverified.",
    "watts": 180,
    "dcV": 20,
    "dcA": 9,
    "acA": null,
    "sources": [
      {
        "label": "GPD · WIN 5 technical specifications",
        "url": "https://www.gpd.hk/gpdwin5techspecs34524234456"
      },
      {
        "label": "GPD · 128 GB launch announcement",
        "url": "https://www.gpd.hk/newsinfo/1080723.html"
      },
      {
        "label": "GPD · device catalogue",
        "url": "https://www.gpd.hk/product"
      },
      {
        "label": "GPD · WIN 5 current family listing",
        "url": "https://www.gpd.hk/gpdwin56773453f"
      },
      {
        "label": "AMD · Max+ 395 specifications",
        "url": "https://www.amd.com/en/products/processors/laptop/ryzen/ai-300-series/amd-ryzen-ai-max-plus-395.html"
      }
    ]
  },
  {
    "id": "studio-m5",
    "name": "Apple Mac Studio · M5 Max",
    "platform": "apple",
    "lan": 10,
    "bw": 614,
    "cpu": "Apple M5 Max with 18 CPU cores.",
    "gpu": "40 GPU cores and a 16-core Neural Engine. macOS uses its own accelerator stack.",
    "memory": "128 GB unified configuration. Lower GPU bins have different bandwidth and memory options.",
    "storage": "512 GB to 8 TB internal SSD options.",
    "io": "4 Thunderbolt 5, 2 USB-A, 2 front USB-C 10 Gbit/s, HDMI, SDXC and 3.5 mm audio.",
    "network": "10 GbE RJ45, Wi-Fi 7, Bluetooth 6, Thread.",
    "chassis": "197 × 197 × 95 mm. 2.7 kg.",
    "thermal": "10–35 °C ambient. 5–90% RH non-condensing.",
    "supply": "Integrated supply. Apple specifies 100–240 V single phase, 50–60 Hz and 480 W maximum continuous power. Internal rail ratings unverified.",
    "cord": "Power cord included. Verify the regional plug, its marking and the chassis inlet. No external DC lead.",
    "watts": null,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "Included as a unified-memory comparator. Maximum continuous system power is separate from an adapter output rating.",
    "sources": [
      {
        "label": "Apple · system specification",
        "url": "https://support.apple.com/en-euro/128107"
      }
    ],
    "ram": 128
  },
  {
    "id": "studio-m4",
    "name": "Apple Mac Studio · M4 Max",
    "platform": "apple",
    "lan": 10,
    "bw": 546,
    "cpu": "Apple M4 Max with 16 CPU cores.",
    "gpu": "40 GPU cores and a 16-core Neural Engine. macOS uses its own accelerator stack.",
    "memory": "128 GB unified configuration. Lower GPU bins have different bandwidth and memory options.",
    "storage": "512 GB to 8 TB internal SSD options.",
    "io": "4 Thunderbolt 5, 2 USB-A, 2 front USB-C 10 Gbit/s, HDMI, SDXC and 3.5 mm audio.",
    "network": "10 GbE RJ45, Wi-Fi 6E, Bluetooth 5.3.",
    "chassis": "197 × 197 × 95 mm. 2.74 kg.",
    "thermal": "10–35 °C ambient. 5–95% RH non-condensing.",
    "supply": "Integrated supply. Apple specifies 100–240 V single phase, 50–60 Hz and 480 W maximum continuous power. Internal rail ratings unverified.",
    "cord": "Power cord included. Verify the regional plug, its marking and the chassis inlet. No external DC lead.",
    "watts": null,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "Included as a unified-memory comparator. Maximum continuous system power is separate from an adapter output rating.",
    "sources": [
      {
        "label": "Apple · system specification",
        "url": "https://support.apple.com/en-ie/122211"
      }
    ],
    "ram": 128
  },
  {
    "id": "mbp14-m5",
    "name": "Apple MacBook Pro 14 · M5 Max",
    "platform": "apple",
    "lan": null,
    "bw": 614,
    "cpu": "M5 Max with 18 CPU cores.",
    "gpu": "40 GPU cores. Use a macOS-compatible backend.",
    "memory": "128 GB unified, 614 GB/s in this chip configuration.",
    "storage": "2, 4 or 8 TB SSD for the specified top GPU configuration.",
    "io": "3 Thunderbolt 5 USB-C ports, MagSafe 3, SDXC, HDMI and 3.5 mm audio.",
    "network": "Wi-Fi 7, Bluetooth 6. No RJ45 listed.",
    "chassis": "312.6 × 221.2 × 15.5 mm, 1.62 kg. 72.4 Wh.",
    "thermal": "Operating range 10–35 °C. Storage −25 to 45 °C.",
    "supply": "96 W USB-C adapter. System line specification 100–240 V, 50–60 Hz. AC amps and DC profile unverified.",
    "cord": "2 m USB-C to MagSafe 3 lead. Regional AC plug and current markings unverified.",
    "watts": 96,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "Canadian M5 Max configuration. Verify model year and display variant.",
    "sources": [
      {
        "label": "Apple Canada · model sheet",
        "url": "https://support.apple.com/en-ca/126318"
      }
    ],
    "ram": 128
  },
  {
    "id": "mbp16-m5",
    "name": "Apple MacBook Pro 16 · M5 Max",
    "platform": "apple",
    "lan": null,
    "bw": 614,
    "cpu": "M5 Max with 18 CPU cores.",
    "gpu": "40 GPU cores. Use a macOS-compatible backend.",
    "memory": "128 GB unified, 614 GB/s in this chip configuration.",
    "storage": "2, 4 or 8 TB SSD for the specified top GPU configuration.",
    "io": "3 Thunderbolt 5 USB-C ports, MagSafe 3, SDXC, HDMI and 3.5 mm audio.",
    "network": "Wi-Fi 7, Bluetooth 6. No RJ45 listed.",
    "chassis": "355.7 × 248.1 × 16.8 mm, 2.15 kg. 100 Wh nominal.",
    "thermal": "Operating range 10–35 °C. Storage −25 to 45 °C.",
    "supply": "140 W USB-C adapter. System line specification 100–240 V, 50–60 Hz. AC amps and DC profile unverified.",
    "cord": "2 m USB-C to MagSafe 3 lead. Regional AC plug and current markings unverified.",
    "watts": 140,
    "dcV": null,
    "dcA": null,
    "acA": null,
    "notes": "Canadian M5 Max configuration. Verify model year and display variant.",
    "sources": [
      {
        "label": "Apple Canada · model sheet",
        "url": "https://support.apple.com/en-ca/126319"
      }
    ],
    "ram": 128
  }
];
