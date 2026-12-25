# Wireless networks for AGV/AMR fleets: measured range, delay, loss, outage and handover

Compiled 2026-12-25. Literature only. Scope: Wi-Fi infrastructure with roaming (802.11r/k/v), mesh and ad hoc (robot-to-robot) links, private 5G for AGVs, sidelink, industrial channel measurement campaigns, and measured Wi-Fi outages on mobile robots. It feeds the follow-on question: "When the central controller or its Wi-Fi link fails, how much work does the fleet lose, and can peer-to-peer reallocation recover it better than a simple backup plan?"

Labels used for every number:
- [MEAS-HW: place] = measured on real hardware, at the named place
- [SIM] = simulation
- [MODEL] = standardised or fitted model, not a measurement of a specific deployment
- [REQ/ASSUMP] = requirement, design target or assumption
- [VENDOR] = vendor-authored or vendor claim

Access level per paper: FT = full text read; AB = abstract or record only; SN = search-engine snippet only.

Retraction check: every key paper with a DOI was checked against Crossref on 2026-12-25 (the work record's `updated-by` field, plus a `filter=updates:<DOI>` query for retraction, correction or expression-of-concern notices). Crossref includes the Retraction Watch data. No notice was found for any of them (results in the per-paper records). We did not query the Retraction Watch database directly.

---

## Q1. What range, latency (mean and tail), packet loss and throughput have been MEASURED for robot-to-robot or mesh links in factories/warehouses?

### Takeaway
Measured robot-to-robot or mesh data from real factories or warehouses is scarce. The best peer-reviewed numbers come from testbeds that are not factories: Haxhibeqiri et al. 2018 (Ghent w-iLab.t testbed, a 2.4 GHz Wi-Fi mesh among mobile nodes), Tardioli et al. 2019 (multi-hop 802.11 among ground robots in tunnels) and Tardioli/Parasuraman/Ögren 2019 (multi-hop ad hoc 802.11 bench tests). In these, single-hop mesh latency is a few ms. Tails reach tens to hundreds of ms when roaming or link breaks happen. Delivery falls sharply with broadcast load and group size. We found no published paper that reports measured robot-to-robot range (distance versus packet delivery) for Wi-Fi, 802.15.4, UWB or 5G sidelink inside a working factory or warehouse.

### Cited Findings
- **Requirements from an AGV producer (Haxhibeqiri et al. 2018; FT)** [REQ/ASSUMP]: robot-to-robot broadcast latency bound < 20 ms; robot speed 0–2 m/s; "robots are not allowed to travel more than two meters without communication. Considering the maximal speed of robots, the maximal continuous outage time should be lower than one second"; 2.4 or 5 GHz unlicensed. — [Haxhibeqiri, Jarchlo, Moerman, Hoebeke, Mobile Information Systems 2018, DOI 10.1155/2018/3918302](https://biblio.ugent.be/publication/8562060/file/8562061.pdf)
- **Infrastructure-only Wi-Fi with forced roaming (same paper)** [MEAS-HW: w-iLab.t wireless testbed, Ghent; 3 APs on 2.4 GHz channels 1/6/11; 2 mobile robots; handovers forced every 10, 20 or 30 s by changing AP transmit power; 10,000 packets every 20 ms over 200 s]:
  - Unicast robot-to-robot latency via APs: mean 3.67 / 3.57 / 3.52 ms; maximum 78 / 73 / 73.8 ms (roaming every 10 / 20 / 30 s).
  - Broadcast latency: mean 6.1 / 5.02 / 4.99 ms; maximum 381 / 275 / 288 ms; third quartile 54.5 ms at 10-s roaming.
  - Authors: "even in this simple setup, our mobile robot solution will never be able to meet the envisioned latency requirements (<20 ms) of broadcast traffic." — [Haxhibeqiri et al. 2018](https://biblio.ugent.be/publication/8562060/file/8562061.pdf)
- **Mesh only, and mixed infrastructure+mesh (same paper)** [MEAS-HW: w-iLab.t]:
  - Mesh-only, with link breaks every 20 s: unicast latency between 2.62 and 17.2 ms; broadcast between 3.04 and 19.9 ms. Latency changes with hop count.
  - Mixed architecture (unicast via APs, broadcast via a mesh on a second radio; 4 robots; handover and link-break frequency 0.1 Hz): unicast maximum fell from ~70 ms to ~11 ms (mean 3.8 ms, max 11.3 ms); broadcast maximum fell from ~300 ms to ~10 ms. — [Haxhibeqiri et al. 2018](https://biblio.ugent.be/publication/8562060/file/8562061.pdf)
- **Broadcast scalability in a mesh (same paper)** [MEAS-HW: w-iLab.t; groups of 8 and 12 nodes; broadcast rates 3.33–33.33 Hz; 50-byte and 20-byte payloads]:
  - Packet loss rises with broadcast frequency and group size (values shown in a figure only).
  - At 20 Hz with 50-byte payloads, 57% (12 nodes) and 40% (8 nodes) of packets arrived over a path of more than one hop. — [Haxhibeqiri et al. 2018](https://biblio.ugent.be/publication/8562060/file/8562061.pdf)
- **Multi-hop ad hoc 802.11 for ROS (Pound; RAS 2019; FT of the arXiv version)** [MEAS-HW: bench, real 802.11 a/b/g/n cards in ad hoc mode, 5 GHz, fixed 6 Mbps; 2-node and 3-node chains; computers, not robots]:
  - 3-node laser flow (1 KB every 20 ms): Pound mean delay 6.8 ms (std 1.4 ms), message delivery ratio 99.4%. Standard ROS-over-TCP: mean delay 3127.6 ms, delivery 7.8%.
  - Reconnection after a 5-s node outage: Pound 1.30–1.53 s; TCP 1.73–2.28 s; NOD 1.96–2.46 s. — [Tardioli, Parasuraman, Ögren, Robotics and Autonomous Systems 111 (2019) 73–87, DOI 10.1016/j.robot.2018.10.009; arXiv version](https://ar5iv.arxiv.org/html/1707.07540)
- **Multi-hop robot teams in tunnels (JFR 2019; FT, author version)** [MEAS-HW: Somport railway tunnel and other tunnels, Spain/France; more than 40 field experiments]:
  - Links of about 300 m between three nodes were "not stable ... causing heavy packet losses".
  - RSSI "can vary about 2-5%" outdoors but shows "variance of up to 30-40%" in tunnels because of fading. As a result, adjacent nodes were often reported as worse links than nodes further apart.
  - The authors measured a packet-delivery-ratio-versus-RSSI curve for 6–54 Mbps rates and set an RSSI threshold that gave close to 100% PDR. Robots were deployed using virtual spring-damper connectivity control. — [Tardioli et al., "Ground robotics in tunnels", J. Field Robotics 2019, DOI 10.1002/rob.21871](https://zaguan.unizar.es/record/89260/files/texto_completo.pdf)
- **5G sidelink between AGVs (IEEE Commun. Mag. 2024; FT of the arXiv version)** [MEAS-HW: industrial test area, Germany; 3 AGVs (1 moving, 2 static); 3GPP Rel-14 PC5 Mode 4 on an SDR stack; 3.7 GHz; 10 MHz; MCS 12; SPS 20 ms; ~10 h over 2 days; ~50 GB]:
  - The paper publishes labelled datasets but reports no packet-delivery, latency or range figures in its text. — [Hernangómez et al., "Toward an AI-Enabled Connected Industry: AGV Communication and Sensor Measurement Datasets", IEEE Commun. Mag. 62(4):90–95, 2024, DOI 10.1109/MCOM.001.2300494](https://ar5iv.labs.arxiv.org/html/2301.03364)
- **Robot-carried AP versus fixed AP (VTC2022-Spring; FT of the arXiv version)** [MEAS-HW: indoor university building; robot streams camera and LiDAR to a station; 2.4 and 5 GHz]:
  - 2.4 GHz, robot moving: mean throughput 12.8–50.2 Mbps; mean delay 47.8–163.6 ms (std up to 270.7 ms).
  - Putting the AP on the robot gave higher throughput but higher delay. — [Pandey & Parasuraman, VTC2022-Spring, DOI 10.1109/VTC2022-Spring54318.2022.9860438](https://arxiv.org/abs/2110.03011v2)

### Inferences
- The Haxhibeqiri numbers suggest that robot-to-robot coordination messages relayed through infrastructure Wi-Fi miss a 20 ms bound when robots roam. A second, mesh-only radio for peer traffic removes most of that tail (max ~10 ms) [MEAS-HW, testbed]. For P2P task reallocation this supports a design in which peer messages do not depend on the AP or controller path.
- In 3-hop and similar chains, the transport layer (TCP over lossy multi-hop) can matter more than the radio: in the Pound bench tests, TCP delivered 7.8% versus 99.4%. A P2P reallocation protocol tested only over single-hop links may overstate how well it will work.
- Range in factories cannot be read off any measured robot-to-robot study we found. Range estimates for a P2P study will have to come from channel models (Q4: NIST path-loss exponents, 3GPP InF) and must be labelled as model-derived.

### Gaps
- We found no published paper that reports measured robot-to-robot packet delivery versus distance (range) inside a working factory or warehouse, for Wi-Fi ad hoc/802.11s, 802.15.4, UWB or 5G sidelink.
- We found no published paper with measured 5G NR sidelink (Rel-16/17) latency or reliability between AGVs. Hernangómez et al. publish LTE-V2X (Rel-14) datasets without summary numbers in the paper text. A TUM NR-sidelink factory study surfaced in search, but it is a simulation and its venue was not verified.
- UWB robot-to-robot work surfaced only as arXiv preprints focused on relative localisation, not data links (listed under Preprints).
- Jarchlo et al. ("To mesh or not to mesh", the Ghent precursor) and a 2024 Rostock multi-radio 802.11s industrial testbed were seen only as snippets (the core.ac.uk PDF returned 403). Their numbers are not used.

---

## Q2. What handover/roaming interruption times have been measured for moving AGVs/robots on industrial Wi-Fi or private 5G?

### Takeaway
Few peer-reviewed papers report a direct "interruption time" for a moving robot. Most report latency tails during mobility.

**Wi-Fi:**
- Enterprise Wi-Fi 6 with an AMR crossing 3 APs gives a 99.9th-percentile RTT of about 58 ms idle and 143 ms with background traffic, even after tuning roaming (AAU 5G Smart Production Lab).
- A later campaign in the same lab measured a 99.9th percentile of 103–112 ms and a 99.99th percentile of 120–135 ms during mobility, with about 0.19–0.20% packet loss.
- Foundational 802.11b measurements put the full handoff at roughly 50–400 ms, dominated by scanning (probe).

**Private 5G:**
- In the same lab, a single-cell (no handover) private 5G SA gave a 99.99th percentile of 18–26 ms.
- The only peer-reviewed figure for private-5G AMR handover interruption that we found is vendor-authored: handovers "complete within 50–80 ms" (Celona, IEEE Access 2026).

### Cited Findings
- **Fink et al., WCNC 2022 (FT)** [MEAS-HW: AAU 5G Smart Production Lab, Aalborg; 3 ceiling-mounted Cisco MR36 Wi-Fi 6 APs; MiR200 AMR at up to 1.5 m/s; ping of 64 B every 50 ms; roam trigger at −85 dBm RSSI (connection otherwise lost at about −93 dBm)]:
  - 99.9th-percentile RTT for optimised single connectivity: 57.6 ms (idle network) and 143 ms (with background traffic). Mean: 3.23 ms and 6.26 ms.
  - Two STAs with packet duplication and a mobility coordinator: 99.9th percentile 30.8 ms idle and 77.1 ms with background traffic.
  - Best-path scheduling: 55.6 ms and 80.7 ms.
  - Abstract: enterprise Wi-Fi "can result in control loop latencies exceeding 100 ms for at least 0.1% of the time, even in those cases where Wi-Fi handover-specific parameters have been optimized." The multi-STA scheme "fully mitigated" handover delays. — [Fink, Mogensen, Rodriguez, Kolding, Karstensen, Pocovi, IEEE WCNC 2022, DOI 10.1109/WCNC51071.2022.9771995](https://vbn.aau.dk/ws/files/468545429/WiFi_multiconn_wcnc22.pdf)
- **Fink et al., European Wireless 2021 (AB only; VDE, ISBN 978-3-8007-5672-8; no DOI seen)** [MEAS-HW: same lab, industrial setting]:
  - Abstract: "optimising channel-related scanning parameters significantly reduces latency at the 99.9%-ile"; IEEE 802.11r gives improvements "to a lesser degree on loaded networks"; "observed latency values exceed the typical requirements assumed for IIoT use cases".
  - No numbers were visible to us (the AAU PDF returned 403). — [TIB record of Fink et al., EW 2021](https://www.tib.eu/en/search/id/vde:565672019)
- **Segura et al., IEEE Access 2024 (FT)** [MEAS-HW: AAU 5G Smart Production Lab, about 40 × 32 m area, clutter about 20%; 5G SA with all base stations emitting the same cell, so no 5G handovers; Wi-Fi 6 on 3 Cisco MR36 APs at 5 GHz; MiR200 AMR looping at 1 m/s; 1–10 active devices; about 1,000,000 ICMP pings per configuration]:
  - Mobility, 64 B packets:
    - Wi-Fi 6: 99.9th percentile 106–112 ms; 99.99th percentile 128–135.2 ms; packet loss 0.186–0.199%.
    - 5G SA: 99.9th percentile 12.5–19.4 ms; 99.99th percentile 17.9–26.2 ms; loss 0.0001–0.0003%.
    - Wi-Fi + 5G duplication: 99.99th percentile 11.9–17.4 ms; 0 loss.
  - Mobility, 1250 B packets:
    - Wi-Fi 6: 99.9th percentile 103–109 ms; 99.99th percentile 120–130.2 ms.
    - 5G SA: 99.99th percentile 26.4–40.7 ms.
  - The authors attribute the Wi-Fi tails in mobility to "APs roaming". — [Segura, Damsgaard, Kabacı, Mogensen, Khatib, Barco, IEEE Access 2024, DOI 10.1109/ACCESS.2024.3404870](https://ieeexplore.ieee.org/ielx7/6287639/6514899/10538029.pdf)
- **Mishra, Shin, Arbaugh 2003 (FT; foundational, pre-2015)** [MEAS-HW: in-building 802.11b networks at the University of Maryland, laptops]:
  - The probe (scan) phase is the main contributor to handoff latency.
  - The Cisco client averaged 399.8 ms. Changing only the client card changed the mean by up to 367.5 ms. Standard deviation was up to 63.2 ms.
  - With tuned probe waits, the estimated handoff fell to about 121 ms (Cisco) and about 33 ms (clients probing 3 channels).
  - Measured latencies "far exceed" the 50 ms VoIP guideline. — [Mishra et al., ACM SIGCOMM CCR 33(2), 2003, DOI 10.1145/956981.956990](https://cs.uwaterloo.ca/~brecht/courses/856/readings/handoff/empirical-analysis-of-handoff.pdf)
- **Haxhibeqiri et al. 2018 (FT)** [MEAS-HW: w-iLab.t, 2.4 GHz]: during forced roaming, unicast latency reached 73–78 ms and broadcast 275–381 ms, against a mean of about 3.5–6 ms (details in Q1). — [Haxhibeqiri et al. 2018](https://biblio.ugent.be/publication/8562060/file/8562061.pdf)
- **Sathya, Toteda, Yavuz, Shah (all Celona Inc.), IEEE Access 2026 (FT, from a vendor-hosted copy)** [VENDOR] [MEAS-HW: unnamed factory/warehouse deployments; AGV scenario 7 "Industrial 5G" radios, AMR scenario 10 radios; 40 MHz in "B48 CBRS (3.5 to 3.7 GHz)"; one-month campaign]:
  - "handovers in the measured deployment complete within 50–80 ms"; "100% handover success rate"; no false-positive emergency stops with a 300 ms (3 × 100 ms) heartbeat timeout.
  - The paper uses "Wi-Fi (120–480 ms RTT, reflecting measured handoff behaviour in the same facility)" as input to a SLAM comparison. How that Wi-Fi figure was measured is not described.
  - All authors work for a private-5G vendor, so the conflict of interest is high. — [Sathya et al., IEEE Access 2026, DOI 10.1109/ACCESS.2026.3724125](https://pages.celona.io/hubfs/Asset/Research%20Papers/Evolution_of_Industry_5.0_Using_AI-Based_AMRs_in_Industrial_Private_5G_Network.pdf)
- **Arendt et al., WFCS 2025 (FT, author version)** [MEAS-HW: Miele washing-machine production facility, Germany; 5 production AGVs; existing Wi-Fi 6 (6 × Cisco Catalyst 9120 APs, 5.68 GHz, 20 MHz) versus temporary Ericsson Private 5G (n78, 3.775 GHz, 50 MHz, DDSU, 4 radios); 16 load-generating UEs; ping 50 B every 20 ms; 5-min runs]:
  - Wi-Fi mean RTT below 5 ms at 20% uplink load, but "outliers above 100 ms already in low load scenarios"; mean above 100 ms at high load.
  - Application-layer loss up to 0.3% (Wi-Fi at 90% load); 0% for 5G.
  - 5G mean about 10 ms, "below 50 ms in all cases" even at 90% load.
  - The paper does not report a separate handover or roaming interruption figure. It notes that the 6 Wi-Fi APs on different channels "could lead to performance drops in the transition areas".
  - Abstract: 5G gave "75 % higher reliability compared to WiFi 6 for the analyzed AGV application". — [Arendt et al., IEEE WFCS 2025, DOI 10.1109/WFCS63373.2025.11077629](https://comnets.etit.tu-dortmund.de/storages/cni-etit/r/Research/Publications/2025/Arendt_2025_WFCS/Arendt_WFCS2025_AuthorsVersion.pdf)
- **Natmeladze et al., Technologies 2025 (FT, MDPI HTML, first ~100k characters)** [MEAS-HW: university SmartTechLab, MiR100 AMR; Wi-Fi 6E versus private 5G SA]:
  - Wi-Fi mean latency 16.54 ms (median 8 ms, max 3120 ms); packet loss 1.71%.
  - 5G mean latency 19.37 ms (max 32 ms); 0% loss.
  - 5G latency stayed 18–30 ms at speeds up to 0.8 m/s; Wi-Fi peaked above 150 ms.
  - No handover interruption time is reported. The paper has internal inconsistencies, such as 19.37 vs 19.38 ms and Wi-Fi 6E vs "2.4 GHz". — [Natmeladze, Piteľ, Židek, Romaniuk, Technologies 13(12):556, 2025, DOI 10.3390/technologies13120556](https://www.mdpi.com/2227-7080/13/12/556)
- **O'Brien et al., JSAN 2025 (FT, MDPI HTML)** [MEAS-HW: University of Limerick smart-manufacturing testbed; Mecabot robot; enterprise dual-band Wi-Fi without 802.11r versus Nokia private 5G; 2 runs on one day]:
  - ICMP mean 7.36 ms (Wi-Fi) versus 15.8 ms (5G); std 17.8 versus 6.03 ms.
  - 13 pings dropped on Wi-Fi, 0 on 5G. 20 sensor readings lost on a 5 Hz UDP stream on Wi-Fi, 0 on 5G.
  - Four Wi-Fi loss periods, three attributed to roaming. Roaming duration was not quantified. — [O'Brien et al., J. Sens. Actuator Netw. 14(6):110, 2025, DOI 10.3390/jsan14060110](https://www.mdpi.com/2224-2708/14/6/110)
- **Sossalla et al., ISCC 2022 (SN only)** [MEAS-HW: 5G SA in a production environment]: without cross-traffic, the 3GPP delay target (< 10 ms for 99.9% of packets) was met for remote control and fleet management. With uplink cross-traffic, upper percentiles rose and the reliability requirements failed. The snippet does not mention handover. — [Sossalla, Rischke, Baier, Itting, Nguyen, Fitzek, IEEE ISCC 2022, DOI 10.1109/ISCC55528.2022.9912791](https://fis.tu-dresden.de/portal/en/publications/private-5g-solutions-for-mobile-industrial-robots(2001aea9-28c7-4ef6-af83-083cc1654140).html)
- **Sudhakaran et al., WFCS 2023 (AB only, Zenodo record)** [MEAS-HW + SIM: robot with multiple Wi-Fi 6 radios in a warehouse, plus simulation of a factory robot]:
  - Claims IEEE 802.1CB redundancy makes roaming have "no delay impact" on the application.
  - A snippet says 802.11r roaming "still involves (Re)Association ... and mobile stations may still experience delays in the order of a few milliseconds". No numbers were seen. — [Sudhakaran et al., "Zero-Delay Roaming for Mobile Robots enabled by Wireless TSN Redundancy", IEEE WFCS 2023, Zenodo DOI 10.5281/zenodo.7704730](https://zenodo.org/records/7704730)
- **Lackner, Hermann, Kuhn, Palm 2024 (SN only)**: a German-language article in *wt Werkstattstechnik online* (DOI 10.37544/1436-4980-2024-04-13, as given in the snippet) reports "5G handover measurement results" for mobile robots on the Reutlingen University campus network. The repository refused connection, so no numbers were seen and peer-review status was not verified. — [Reutlingen repository record](https://publikationen.reutlingen-university.de/frontdoor/index/index/docId/5019)

### Inferences
- For Wi-Fi, a realistic per-roam disruption for a moving robot on enterprise Wi-Fi 6 is tens to low hundreds of ms in the latency tail [MEAS-HW, AAU lab, 3 APs]. Single-AP-to-AP roaming does not usually reach the 1 s heartbeat timeout used by Arendt's AGVs. Failed roams do, and turn into multi-second outages (see Q3, Bae et al.).
- For private 5G, measured tails without handover are 18–41 ms at the 99.99th percentile [MEAS-HW]. The handover interruption itself (50–80 ms) rests on one vendor-authored source and should be treated as provisional.
- Dual-link or duplication schemes (two Wi-Fi STAs, or Wi-Fi + 5G) cut the 99.9th/99.99th percentile by roughly half or more and gave 0 loss in the AAU lab [MEAS-HW]. This is a "simple backup" baseline that the follow-on study could compare against P2P reallocation.

### Gaps
- We found no published peer-reviewed paper that measures the user-plane handover interruption time (ms) of a private 5G NR network for a moving AGV/AMR, apart from the vendor-authored Sathya et al. 2026. Vendor web figures (Firecell, about 35 ms intra-gNB) are not used as evidence.
- We found no published paper that measures 802.11r/k/v roaming interruption time in ms on an AGV in a working factory. Fink et al. EW 2021 does this in a lab, but its numbers were not accessible to us.
- The Fré et al. DSN-S 2023 measurements in electronics assembly lines (DOI 10.1109/DSN-S58398.2023.00019) were seen only as a title. Kabacı et al. IEEE Access 2025 (Wi-Fi 6 vs MulteFire vs 5G, including mobile conditions, DOI 10.1109/ACCESS.2025.3587452) was seen only as an abstract.

---

## Q3. How often, and for how long, do mobile robots lose their Wi-Fi link in measured deployments?

### Takeaway
There is one peer-reviewed measurement of outage frequency and duration from a production AGV fleet: two companion IEEE ICTC 2025 papers by Chung-Ang University and Hyundai Motor Group, based on logs from a car factory on Wi-Fi 6.
- **Frequency:** about 1,100–1,200 disconnections of 3 s or longer over about 3.5 months. One paper places this at about 80 AGVs and more than 40 APs.
- **Duration:** about 4.7 s mean (from totals); means of 3–9 s by cause; a maximum of 30 s.
- **Cause:** most events start with a roaming attempt.

Other robot studies only show that outages happen (minutes-long losses at coverage edges, a handful of loss periods per run). We found no published paper that reports outage-duration distributions for warehouse AMR fleets.

### Cited Findings
- **Bang, Shin, Paek, IEEE ICTC 2025 (FT)** [MEAS-HW: "real car manufacturing factory in United States"; "over 108 days from December 2024 to March 2025"; "more than 40 APs and 80 AGVs"; Wi-Fi]:
  - Counting only disconnections ≥ 3 s ("disconnections exceeding 3 seconds noticeably disrupt factory operations"): 1,164 events; total disconnection time 5,489 s; disconnection ratio 0.00082% of timesteps.
  - "disconnections occur at least once per day".
  - RTT between AGV and AP is "in the majority of scenarios ... under 20 ms", with instances above 100 ms. Latency becomes unstable just before and after each disconnection.
  - "approximately 27% of all disconnections and up to 81% of severe disconnection cases exceeding 6 seconds are tightly coupled to Wi-Fi roaming failures." — [Bang, Shin, Paek, "Anomaly Detection of AGV Communication Failures in Factory Wi-Fi Network", ICTC 2025, pp. 667–670, DOI 10.1109/ICTC66702.2025.11387901](https://nsl.cau.ac.kr/papers/ictc/ictc2025-bang-wifi-anomaly.pdf)
- **Bae, Shin, Paek, IEEE ICTC 2025 (FT)** [MEAS-HW: "car manufacturing factory, where dozens of APs are installed and several dozen AGVs are in operation"; IEEE 802.11ax (Wi-Fi 6); APs "roughly evenly spaced"; 3.5 months of monitor and kernel (dmesg) logs]:
  - Counts: disconnections > 6 s: 181 events. Disconnections ≥ 3 s: 1,131 events, of which 331 had complete dmesg logs and were analysed.
  - 85.84% of analysed events began with an AGV roaming attempt.
  - Scenario shares: roaming failure 28.91%; disconnection after a successful roam 57.53%; non-roaming 13.55%.
  - Durations by pattern (mean [min–max] s):

    | Pattern | Share | Mean [min–max] s |
    |---|---|---|
    | Roaming failure | 28.91% | 5.1 [3–24] |
    | Failure to get beacon after roam | 23.79% | 5.2 [3–23] |
    | DEAUTH_LEAVING after roam (AGV-initiated) | 19.57% | 9.3 [7–30] |
    | DEAUTH received after roam (AP-initiated) | 14.15% | 5.4 [3–9] |
    | Non-roaming DEAUTH_LEAVING | 7.53% | 7.4 [3–26] |
    | PREV_AUTH_NOT_VALID | 4.21% | 3.8 [3–5] |
    | AddBA failure | 1.20% | 3.0 [3–3] |
    | High packet error rate | 0.60% | 3.2 [3–4] |

  - "a successful roam does not guarantee a stable connection." The direct causes are client chip, firmware or driver behaviour as often as AP behaviour. Root causes are left open. — [Bae, Shin, Paek, "Diagnosing AGV Wi-Fi Disconnection via dmesg Logs: A Real-World Factory Case Study", ICTC 2025, pp. 864–867, DOI 10.1109/ICTC66702.2025.11389080](https://nsl.cau.ac.kr/papers/ictc/ictc2025-bae-wifi-dmesg.pdf)
  - Note: both papers acknowledge Hyundai Motor Group for "real AGV–AP Wi-Fi communication logs from their car manufacturing factory". Neither says the two datasets are the same. Their counts of ≥ 3 s events differ (1,164 vs 1,131).
- **Arendt et al., WFCS 2025 (FT)** [MEAS-HW: Miele factory]: AGV 5, which operates in an extended area, had worse Wi-Fi coverage "up to where connectivity is not always guaranteed". AGVs stop if a heartbeat is not returned within 1 s or a waypoint confirmation is missing [REQ/ASSUMP: application design]. Outage counts are not reported. — [Arendt et al. 2025](https://comnets.etit.tu-dortmund.de/storages/cni-etit/r/Research/Publications/2025/Arendt_2025_WFCS/Arendt_WFCS2025_AuthorsVersion.pdf)
- **Natmeladze et al. 2025 (FT)** [MEAS-HW: lab, MiR100]: Wi-Fi "lost all data transmission between the 12th and 15th minute" of a run, an outage of about 3 minutes, at the corridor end. Connection loss occurred around −81 dBm, while 5G held near −111 dBm. — [Natmeladze et al. 2025](https://www.mdpi.com/2227-7080/13/12/556)
- **Pandey & Parasuraman, VTC2022-Spring (FT, arXiv version)** [MEAS-HW: indoor building]: "connectivity loss" (delay probe timing out above 2 s) took up 9.6% of the time (2.4 GHz, AP on robot, internal adapter) and 11.9% (5 GHz case), near the far end of the trajectory. Other configurations: 0–0.6%. In one case the robot "got disconnected after the right-most room". — [Pandey & Parasuraman 2022](https://arxiv.org/abs/2110.03011v2)
- **O'Brien et al. 2025 (FT)** [MEAS-HW: Limerick testbed]: 4 Wi-Fi packet-loss periods in one run (3 from roaming, 1 possibly a fallback to 2.4 GHz), 0 in another run. Durations were not quantified. — [O'Brien et al. 2025](https://www.mdpi.com/2224-2708/14/6/110)
- **Requirement for comparison** [REQ/ASSUMP]: continuous outage < 1 s (AGV producer requirement, Haxhibeqiri et al. 2018); 300 ms heartbeat timeout (Sathya et al. 2026, vendor); 1 s heartbeat timeout (Arendt et al. 2025 AGV system).

### Inferences
These are our arithmetic from the Bang et al. totals, labelled [derived from MEAS-HW]:
- Mean outage ≈ 5,489 s / 1,164 ≈ 4.7 s.
- About 10.8 events of ≥ 3 s per day across the fleet (1,164 / 108).
- About 0.13 events per AGV per day, roughly one ≥ 3 s outage per AGV every 7–8 calendar days, assuming all 80 AGVs were active over all 108 days. Operating hours were not reported, so the per-operating-hour rate is unknown.

From Bae et al.: about 16% of ≥ 3 s events exceed 6 s (181 / 1,131).

For the follow-on study, the measured Wi-Fi link outages of individual AGVs are mostly short (3–10 s, max about 30 s) and roughly one per AGV-week. Every one of them exceeds the 1 s or 300 ms heartbeat timeouts, so each would stop the AGV. A fleet-level loss model can therefore treat link outages as frequent, short and per-vehicle (independent stops). A central-controller failure is a different, fleet-wide event, and we found no measured rate for it.

### Gaps
- We found no published paper that measures how often, or how long, the central fleet controller (server or fleet manager) or the whole Wi-Fi network fails in an AGV/AMR deployment. The ICTC studies count per-AGV link disconnections only.
- We found no published paper that reports per-operating-hour outage rates, full outage-duration distributions (CDFs) or spatial clustering of outages (coverage holes) for warehouse AMR fleets. Trade-press and vendor material (Belden, Zebra/Aruba, Performance Networks) describes "intermittent disconnections" without published methods and is not used.
- The two ICTC papers are 4-page conference papers, single-site, with Hyundai-supplied data. Whether they share one dataset is unclear.

---

## Q4. Which measurement campaigns exist for industrial wireless channels, and what do they say about coverage holes?

### Takeaway
NIST's campaign (Candell et al. 2017; a government report, not peer-reviewed) measured three industrial sites at 2.245 and 5.4 GHz.
- In the automotive factory, path-loss exponents were 3.9–5.9 beyond a 30 m breakpoint (versus about 1.8–1.9 in open space).
- Mean RMS delay spread was about 115–162 ns, and Rician K-factors averaged about 3 dB, meaning strong multipath.

3GPP TR 38.901 InF (a model, not a measurement) codifies these effects:
- NLOS path loss with shadowing σ = 4.0–7.2 dB.
- Clutter-dependent line-of-sight probability.

None of these campaigns maps "coverage holes" as such. The robot studies show coverage edges where Wi-Fi fails (Arendt AGV 5; Natmeladze corridor end; Pandey far rooms) while a ceiling-mounted private 5G kept coverage. The rest of the evidence on coverage holes is design-level: robots acting as mesh relays to bridge them (Haxhibeqiri).

### Cited Findings
- **NIST TN 1951 (government technical note, not peer-reviewed; FT)** [MEAS-HW: "multi-acre transmission assembly factory typical of the automotive industry"; NIST Gaithersburg machine shop; NIST Boulder steam plant; NIST open-area test site (OATS) as reference; spread-spectrum correlation sounder; fixed transmitter, receiver moved continuously; 2.245 and 5.4 GHz]:
  - Path-loss exponent γ2 (second-segment slope):

    | Site | γ2 |
    |---|---|
    | Automotive plant | 4.3 / 5.9 (2.2 GHz external / internal route); 3.9 / 5.8 (5.4 GHz) |
    | Machine shop | 1.9 / 1.6 |
    | Steam plant | 2.7 / 2.8 |
    | OATS | 1.8 / 1.9 |

    Inflection point at 30 m for the automotive plant.
  - Mean RMS delay spread E(mean): automotive plant 115.5–162.1 ns; machine shop 70.1–74.3 ns; steam plant 36.1–45.4 ns; OATS 5.8–6.1 ns.
  - Mean Rician K: industrial sites −4.3 to 5.9 dB, versus 12.2–21.9 dB at OATS. In the automotive factory, 75% of K values are above 4 dB, 50% above 6 dB and fewer than 1% above 20 dB.
  - "For industrial settings, a LOS situation is seldom the case especially for mobile platforms."
  - Raw data and code are public. — [Candell, Remley, Quimby, Novotny, Curtin, Papazian, Kashef, Diener, NIST TN 1951, Jan 2017, DOI 10.6028/NIST.TN.1951](https://nvlpubs.nist.gov/nistpubs/TechnicalNotes/NIST.TN.1951.pdf)
- **NIST companion items (government; AB/SN)**: the dataset "Radio Frequency Measurements for Selected Manufacturing and Industrial Environments" (2016; complex impulse responses at 2.4 and 5 GHz), and NIST TN 1941 (Candell & Moayeri 2016), which turns the measurements into channel models for Zigbee and Wi-Fi-like radios. — [NIST data record](https://data.nist.gov/pdr/lps/356944A3D8670CF4E0531A570681CBA51468); [NIST TN 1941 page](https://www.nist.gov/node/1119042)
- **3GPP TR 38.901 v16.1.0, Indoor Factory (InF) [MODEL; standards document, not peer-reviewed; FT]**:
  - Sub-scenarios: InF-SL, InF-DL, InF-SH, InF-DH (sparse/dense clutter, low/high base station) and InF-HH (both ends high).
  - NLOS path loss:

    | Sub-scenario | PL formula (dB; d3D in m, fc in GHz) | σSF |
    |---|---|---|
    | InF-SL | 33 + 25.5 log10(d3D) + 20 log10(fc) | 5.7 dB |
    | InF-DL | 18.6 + 35.7 log10(d3D) + 20 log10(fc) | 7.2 dB |
    | InF-SH | 32.4 + 23.0 log10(d3D) + 20 log10(fc) | 5.9 dB |
    | InF-DH | 33.63 + 21.9 log10(d3D) + 20 log10(fc) | 4.0 dB |

    NLOS loss is the maximum of the NLOS and LOS formulas.
  - LOS path loss: 31.84 + 21.50 log10(d3D) + 19.00 log10(fc). We could not read the σSF digit cleanly in our extract.
  - Validity 1 ≤ d3D ≤ 600 m. LOS probability depends on clutter density, size and height; InF-HH has LOS probability = 1.
  - Evaluation halls: 120 × 60 m (SL, DH) and 300 × 150 m (DL, SH). Base-station height 1.5 m (SL, DL) or 8 m (SH, DH). — [ETSI TR 138 901 V16.1.0 (2020-11)](https://www.etsi.org/deliver/etsi_tr/138900_138999/138901/16.01.00_60/tr_138901v160100p.pdf)
- **Schmieder et al., EuCAP 2020 (SN only)** [MEAS-HW: indoor industrial environment, 3.7 and 28 GHz]: compared with 3GPP InF; "path loss and RMS delay and angle spread show the unique nature of industrial indoor environments". — [Schmieder et al., EuCAP 2020, DOI 10.23919/EuCAP48036.2020.9135943](https://arxiv.org/pdf/2004.11561)
- **Tanghe et al., IEEE TWC 2008 (SN only; foundational, pre-2015)** [MEAS-HW: industrial sites, 900/2400/5200 MHz]: large-scale fading fits a one-slope path-loss model with lognormal shadowing. Temporal fading is Ricean, with K-factors that are themselves lognormal. — [Tanghe et al., "The industrial indoor channel: large-scale and temporal fading at 900, 2400, and 5200 MHz", IEEE TWC 7(7), 2008, DOI 10.1109/TWC.2008.070143](https://core.ac.uk/download/55820337.pdf)
- **Coverage edges observed by robots** [MEAS-HW]:
  - Arendt et al. 2025: Wi-Fi AGVs 1–4 had a mean RSSI of about −57 dBm, while AGV 5 had worse coverage and connectivity "not always guaranteed". 5G RSRP stayed above −100 dBm for all AGVs.
  - Natmeladze et al. 2025: Wi-Fi dropouts toward the corridor end. 5G RSSI stayed between −65 and −90 dBm on the return path with no dropouts.
  - Pandey & Parasuraman 2022: the robot disconnected beyond the right-most room. — [Arendt 2025](https://comnets.etit.tu-dortmund.de/storages/cni-etit/r/Research/Publications/2025/Arendt_2025_WFCS/Arendt_WFCS2025_AuthorsVersion.pdf); [Natmeladze 2025](https://www.mdpi.com/2227-7080/13/12/556); [Pandey 2022](https://arxiv.org/abs/2110.03011v2)
- **Mesh to bridge coverage holes (Haxhibeqiri 2018)** [MEAS-HW: w-iLab.t; AP loss emulated with wpa_cli every 10 s; up to 3 hops to the anchor]: outage time was "related solely to the configuration of different parameters, being the AP connection monitor time and link break detection time" (AP monitor interval 1 s; link-break detection 150 ms; beacon interval 50 ms). — [Haxhibeqiri et al. 2018](https://biblio.ugent.be/publication/8562060/file/8562061.pdf)

### Inferences
- With γ ≈ 4–6 in a dense automotive hall beyond about 30 m [MEAS-HW, NIST], received power drops 40–60 dB per decade of distance. Peer-to-peer links between AGVs at floor level, which sit below the clutter like InF-SL/DL, will lose a lot more per metre than ceiling-AP links (InF-SH/DH). A P2P reallocation study should model short, clutter-dependent peer range, and should label it [MODEL].
- Strong multipath with low K-factors means links fade over small displacements. Short outages at roam boundaries and behind racks fit this. It is consistent with the 3–30 s outages in Q3, though the channel data alone cannot predict outage durations.

### Gaps
- We found no published paper that maps coverage holes, meaning the spatial area fraction below a service threshold, for an operational AGV/AMR fleet and links them to outages.
- We did not open NIST AMS 300-4 ("Guide to industrial wireless systems deployments") or the NIST Candell et al. journal versions. These are other places to look.
- The 3GPP InF figures are a model. The underlying measurement contributions were not traced in this pass.

---

## Q5. Are there papers on multi-robot mesh networking for coordination (communication-aware coordination, connectivity maintenance) with measured results?

### Takeaway
Yes, but the measured results come from tunnels, labs and testbeds, not from factories or warehouses:
- connectivity-maintaining robot chains in tunnels (Tardioli et al. JFR 2019);
- a hybrid infrastructure+mesh robot node for an AGV producer (Haxhibeqiri et al. 2018, testbed);
- a multi-hop ROS transport for robot teams (Pound, RAS 2019, bench).

Communication-aware coordination with learned signal maps appears mainly in preprints. We found no published paper that measures fleet task performance (work lost or recovered) under controller or Wi-Fi failure for P2P versus centralised coordination on real AGVs.

### Cited Findings
- **Tardioli et al. JFR 2019 (FT)** [MEAS-HW: tunnels; more than 40 field experiments over 10 years]: robots deployed and moved using link-quality-driven virtual spring-damper controllers, with safe, controlled and forbidden link-quality zones, to keep a multi-hop chain to the base. The RT-WMP protocol gave real-time delivery guarantees. A fixed RSSI threshold, picked from the measured PDR-versus-RSSI curve, gave close to 100% PDR. — [Tardioli et al. 2019](https://zaguan.unizar.es/record/89260/files/texto_completo.pdf)
- **Haxhibeqiri et al. 2018 (FT)** [MEAS-HW: w-iLab.t]: robots with two radios act as anchors (relays) for robots that lose AP coverage. Multi-hop anchoring up to 3 hops was demonstrated. Outage time depends on the monitor and detection timers (1 s, 150 ms). — [Haxhibeqiri et al. 2018](https://biblio.ugent.be/publication/8562060/file/8562061.pdf)
- **Pound (RAS 2019; FT of the arXiv version)** [MEAS-HW: bench]: multi-master ROS over ad hoc multi-hop with prioritisation cut delay and jitter by one to three orders of magnitude versus TCP on 2-hop chains (figures in Q1). — [Tardioli, Parasuraman, Ögren 2019](https://ar5iv.arxiv.org/html/1707.07540)
- **Poberezkin et al., Artificial Life and Robotics 2022 (AB only)** [MEAS-HW]: a Wi-Fi/4G ROS platform for a teleoperated assembly and repair robot. A network-failure detection algorithm keeps the robot safe until the link is restored. The abstract mentions experiments with statistical analysis; no numbers were seen. — [Poberezkin, Roozbahani, Alizadeh, Handroos 2022, DOI 10.1007/s10015-022-00792-5](https://link.springer.com/content/pdf/10.1007/s10015-022-00792-5.pdf)
- **Hsieh et al., JFR 2008 (SN only; foundational, pre-2015)** [MEAS-HW: multi-robot testbed in three urban environments]: radio signal-strength maps built for planning multi-robot link maintenance; signal-strength monitoring compared with throughput. — [Hsieh et al. 2008](https://www.cis.upenn.edu/~cjtaylor/PUBLICATIONS/pdfs/HsiehJFR08.pdf)

### Inferences
- The measured evidence supports three building blocks for a P2P fallback: robot-relayed mesh to bridge holes, link-quality-aware motion, and robust multi-hop transport. None of it measures task-level outcomes (jobs completed or lost) under controller failure. The follow-on study would be first-of-kind on that point, or would need to rely on simulation [SIM].

### Gaps
- We found no published paper that measures, on real AGVs or AMRs in a factory or warehouse, task throughput or work lost when the central controller or Wi-Fi fails, with or without peer-to-peer reallocation.
- The connectivity-maintenance work with learned RSSI maps (Yang et al. 2024) and robotic MANET corridor experiments (Mehta & Arrichiello) surfaced only as preprints.

---

## Key paper records

Format: Problem / Method / Nodes / Sim or HW / Technology / Failures tested / Baselines / Main result / Leaves open / Access / Retraction check.

1. **Bang, Shin, Paek 2025, ICTC, DOI 10.1109/ICTC66702.2025.11387901** — Problem: detect AGV Wi-Fi communication failures. Method: analysis of 108 days of AGV/AP telemetry; XGBoost vs MTAD-GAT anomaly detection on RSSI, bitrate and Tx bytes. Nodes: 80 AGVs, >40 APs, US car factory. Real HW logs. Wi-Fi. Failures: natural disconnections ≥ 3 s (1,164). Baselines: supervised vs unsupervised detectors. Result: 5,489 s total outage; RTT mostly < 20 ms; 27% of all and 81% of > 6 s disconnections tied to roaming failure; F1 0.92 (XGBoost, roaming labels) and 0.88 (deep model, combined labels). Leaves open: root causes; per-hour rates; which anomalies lead to disconnections. FT. Retraction: no Crossref notice.
2. **Bae, Shin, Paek 2025, ICTC, DOI 10.1109/ICTC66702.2025.11389080** — Problem: the causes of AGV Wi-Fi disconnections. Method: kernel dmesg logs ±5 s around each event; manual pattern classification. Nodes: "several dozen" AGVs, "dozens" of APs, car factory, Wi-Fi 6, 3.5 months. Real HW. Failures: 1,131 events ≥ 3 s (181 > 6 s); 331 analysed. Baselines: none. Result: 8 patterns; 85.84% start with a roam attempt; durations mean 3.0–9.3 s, max 30 s (table in Q3). Leaves open: root causes. FT. Retraction: none.
3. **Arendt et al. 2025, WFCS, DOI 10.1109/WFCS63373.2025.11077629** — Problem: private 5G vs existing Wi-Fi 6 for a production AGV application. Method: STING distributed measurement units; RTT under 20/50/90% uplink load; radio environment maps. Nodes: 5 AGVs, 16 static UEs, 6 Wi-Fi APs, 4 5G radios; Miele plant. Real HW. Failures: load and congestion only; AGV stops on 1 s heartbeat loss. Baseline: Wi-Fi 6. Result: Wi-Fi mean < 5 ms at low load but > 100 ms outliers, up to 0.3% loss; 5G about 10 ms, < 50 ms, 0% loss; "75 % higher reliability". Leaves open: handover times, long-term outage statistics. FT (author version). Retraction: none.
4. **Fink et al. 2022, WCNC, DOI 10.1109/WCNC51071.2022.9771995** — Problem: Wi-Fi handover latency for AMRs. Method: two-STA multi-connectivity (packet duplication, best path) with a mobility coordinator. Nodes: 1 AMR (MiR200, ≤ 1.5 m/s), 3 Wi-Fi 6 APs, plus background devices. Real HW, AAU lab. Failures: roaming, background load. Baseline: optimised single connectivity. Result: 99.9th-percentile RTT 57.6/143 ms → 30.8/77.1 ms (idle/loaded). Leaves open: factory scale, many robots. FT. Retraction: none.
5. **Segura et al. 2024, IEEE Access, DOI 10.1109/ACCESS.2024.3404870** — Problem: scalability of 5G SA vs Wi-Fi 6 vs multi-connectivity. Method: about 10^6 pings per configuration, 1–10 devices, stationary and mobile (MiR200, 1 m/s). Real HW, AAU lab. Failures: Wi-Fi roaming (3 APs); 5G single cell, so no handover. Result: mobility 99.99th percentile Wi-Fi 128–135 ms vs 5G 18–26 ms; loss 0.19–0.20% vs ≤ 0.0003%; multi-connectivity 0 loss. Leaves open: 5G handover; large fleets. FT. Retraction: none.
6. **Haxhibeqiri et al. 2018, Mobile Inf. Syst., DOI 10.1155/2018/3918302** — Problem: robust robot-to-robot and robot-to-controller communication for AGVs. Method: Click-router node with infrastructure, mesh (DYMO) and hybrid modes; anchoring for coverage holes. Nodes: 2–4 mobile robots and up to 12 nodes, 3 APs; w-iLab.t testbed. Real HW (testbed). Failures: forced roaming, link breaks, emulated AP loss. Baselines: infrastructure-only and mesh-only. Result: roaming tails of 73–78 ms (unicast) and 275–381 ms (broadcast); the hybrid cuts maxima to about 10–11 ms. Leaves open: factory validation; long-term statistics. FT. Retraction: none.
7. **Sathya et al. 2026, IEEE Access, DOI 10.1109/ACCESS.2026.3724125 [VENDOR]** — Problem: AMRs on private 5G. Method: deployment telemetry plus analysis. Nodes: 7 or 10 radios; fleet size not clearly stated in the parts read. Real HW (unnamed sites). Failures: handover. Baseline: Wi-Fi, described rather than measured in detail. Result: handovers 50–80 ms; 100% success; 300 ms heartbeat with no false stops over one month. Leaves open: independent replication; methods detail. FT (vendor-hosted copy). Retraction: none. High conflict of interest.
8. **Natmeladze et al. 2025, Technologies, DOI 10.3390/technologies13120556** — Problem: Wi-Fi 6E vs private 5G SA for AMR motion control. Nodes: 1 MiR100, lab. Real HW. Result: Wi-Fi 1.71% loss, max 3,120 ms, about 3-minute outage; 5G 0% loss, max 32 ms. Leaves open: internal inconsistencies; single lab. FT (HTML, partial). Retraction: none.
9. **O'Brien et al. 2025, JSAN, DOI 10.3390/jsan14060110** — Problem: robot-based network diagnostics. Nodes: 1 robot, Limerick testbed. Real HW. Result: 4 Wi-Fi loss periods (3 roaming); 13 vs 0 lost pings. Leaves open: durations; only 2 runs. FT (HTML, partial). Retraction: none.
10. **Pandey & Parasuraman 2022, VTC2022-Spring, DOI 10.1109/VTC2022-Spring54318.2022.9860438** — Problem: Wi-Fi performance on a ROS robot. Nodes: 1 robot, indoor building. Real HW. Result: connectivity loss 0–11.9% of time; mean delay 48–164 ms. FT (arXiv version). Retraction: none.
11. **Mishra, Shin, Arbaugh 2003, ACM CCR, DOI 10.1145/956981.956990 (foundational)** — Problem: 802.11 handoff latency. Real HW laptops. Result: mean handoff up to 399.8 ms; probe phase dominant; card-dependent. FT. Retraction: none.
12. **Tardioli et al. 2019, JFR, DOI 10.1002/rob.21871** — Problem: robot teams in tunnels. Real HW field experiments. Result: tunnel RSSI variance 30–40%; ~300 m links unstable; RSSI-to-PDR thresholds; spring-damper connectivity control. FT. Retraction: none.
13. **Tardioli, Parasuraman, Ögren 2019, RAS, DOI 10.1016/j.robot.2018.10.009** — Problem: ROS over multi-hop wireless. Real HW bench (2–3 nodes). Result: delivery 99.4% vs 7.8% (TCP) over 2 hops; reconnection 1.3–1.5 s. FT (arXiv). Retraction: none.
14. **Hernangómez et al. 2024, IEEE Commun. Mag., DOI 10.1109/MCOM.001.2300494** — Problem: AGV communication datasets. Nodes: 3 AGVs (sidelink); 1 robot (LTE campus network). Real HW. Result: datasets only; no performance numbers in the text. FT (arXiv). Retraction: none.
15. **NIST TN 1951 (2017), DOI 10.6028/NIST.TN.1951 (government report, not peer-reviewed)** — Problem: industrial propagation. Real HW sounder at 3 sites. Result: γ up to 5.9; delay spread up to about 162 ns; K about −4 to 6 dB. FT. Retraction: not applicable (no Crossref notices found).
16. **Ansari et al. 2022, Electronics, DOI 10.3390/electronics11030412** — 5G trials at Kista and Reutlingen; about 1 ms one-way latency over the air with a URLLC prototype; latency depends on packet size, direction, configuration and device. Not mobile-robot specific. AB. Retraction: none.
17. **Sossalla et al. 2022, ISCC, DOI 10.1109/ISCC55528.2022.9912791** — 5G SA for mobile robots; the < 10 ms at 99.9% target was met without cross-traffic and failed with uplink cross-traffic. SN. Retraction: none.
18. **Rischke et al. 2021, IEEE Access, DOI 10.1109/ACCESS.2021.3108423** — 5G SA/NSA campus measurement study (packet-core delays). SN only; not opened (DOAJ and IEEE pages blocked). Retraction: none.
19. **Kampen et al. 2021, WiMob, DOI 10.1109/WIMOB52687.2021.9606399** — AGV wireless requirements (cited by both ICTC papers). AB (record only). Retraction: none.
20. **Fré et al. 2023, DSN-S, DOI 10.1109/DSN-S58398.2023.00019** — Wi-Fi 4/6 and 5G SA in assembly lines. Title only (SN). Retraction: none.
21. **Schmieder et al. 2020, EuCAP, DOI 10.23919/EuCAP48036.2020.9135943** — SN. Retraction: none.
22. **Tanghe et al. 2008, IEEE TWC, DOI 10.1109/TWC.2008.070143 (foundational)** — SN. Retraction: none.

---

## Preprints — not used as evidence

Also listed here: non-peer-reviewed theses and vendor claims.
- Yang et al. 2024, arXiv 2410.05798, "Integrating Online Learning and Connectivity Maintenance for Communication-Aware Multi-Robot Coordination": real point-to-point RSSI dataset; asymmetric robot-to-robot links; thresholds −25/−30 dB. SN. [link](https://arxiv.org/abs/2410.05798v1)
- Mehta & Arrichiello, arXiv 1312.2526, "Connectivity maintenance by robotic Mobile Ad-hoc NETwork": 5 ground robots, indoor multi-hop; "very limited" packet loss. SN. [link](https://arxiv.org/pdf/1312.2526)
- Cena, Chiavassa, Scanzio, arXiv 2512.03569: Wi-Fi for AMRs and the plant backbone. SN. [link](https://arxiv.org/html/2512.03569v1)
- arXiv 2604.24501, mobility management for edge-AI offloading in 5G O-RAN: indoor n78 testbed; queueing delay < 20 ms steady but > 200 ms during handover (a phone walking, not a robot). SN. [link](https://arxiv.org/pdf/2604.24501)
- arXiv 1808.03907, single-hop multi-gateway 802.15.4e TSCH: no packet loss at handover with synchronised gateways; "tens of seconds" handover latency without synchronisation. Publication status not verified. SN. [link](https://arxiv.org/abs/1808.03907v1)
- arXiv 2107.05563, Bluetooth mesh for logistics robots. Publication status not verified. SN. [link](https://arxiv.org/abs/2107.05563v1)
- arXiv 2203.12832, DARPA SubT heterogeneous mesh: about 10 Mbit/s throughput limit. Publication status not verified. SN. [link](https://arxiv.org/pdf/2203.12832)
- arXiv 2407.03091, ROS 2 middleware over an 802.11s mesh (MikroTik, 2.4 GHz). SN. [link](https://arxiv.org/pdf/2407.03091)
- arXiv 2404.18313, Multi-Link Operation and a wireless digital twin for roaming. SN. [link](https://arxiv.org/pdf/2404.18313)
- UWB multi-robot relative localisation, not data links: arXiv 2203.11004, 2406.16679, 2304.06264, 2610.11141, 2304.03837, 2504.14376. SN.
- arXiv 2610.08618, Sionna–Isaac Sim co-simulation [SIM]: outage 7.9 s on the shortest path vs 1.3 s with a signal-aware planner. SN. [link](https://arxiv.org/pdf/2610.08618)
- WifiRoam simulator (UPF) [SIM]. SN. [link](https://www.upf.edu/documents/d/fwilhelmi/wifiroam-pdf)
- Not peer-reviewed: AAU master's thesis, "Enhanced Wi-Fi 6 Wireless Communication Systems for Industrial Use Cases Requiring Mobility" (2021). Handover raised the 99.9th-percentile latency from 63 to 297 ms under background traffic; 802.11r pre-authentication plus fewer scanned channels gave 174 ms. SN. [link](https://projekter.aau.dk/enhanced-wi-fi-6-wireless-communication-systems-for-industrial-use-cases-requiring-mobility-60d7198f.html)
- Vendor claims, not evidence:
  - Firecell: about 35 ms intra-gNB user-plane interruption; RACH adds 20–35%; < 50 ms target for AMRs. [link](https://firecell.io/5g-handover-for-amrs-key-metrics/)
  - Celona web page: > 98% handover success and about 1/4 of Wi-Fi's handover time with 400 AGVs. [link](https://celona.io/agv-amr)
  - Moxa: "3 to 5 seconds" typical roaming recovery. [link](https://event.moxa.com/newsletter/connection/2019/02/feat_01.html)
  - Performance Networks: 12–20 dB gap between predicted surveys and AMR-measured signal. [link](https://www.electronicsforu.com/special/designing-reliable-wi-fi-for-automated-warehouses-supporting-amrs-scanners-and-industrial-iot)
- Simulation-only journal paper, not used: Soya, Iijima, So, "AGV path selection method considering communication information", EURASIP JWCN 2026, DOI 10.1186/s13638-026-02590-0 [SIM]. AB.

---

## Search log

All queries were run on 2026-12-25. "Shown" = result links displayed by the tool. "New" = new relevant papers (peer-reviewed or government) first found by that query.

| # | Engine / database | Exact query | Shown | New relevant |
|---|---|---|---|---|
| 1 | WebSearch (standard) | AGV Wi-Fi roaming handover time measurement factory | 10 | 4 (Bae 2025; Bang 2025; Arendt 2025; Fink EW 2021) |
| 2 | WebSearch | private 5G AGV handover interruption time measured industrial campus | 10 | 2 (Sossalla 2022; Lackner 2024) |
| 3 | WebSearch | Candell NIST industrial wireless radio propagation measurements | 10 | 2 gov (NIST TN 1951; TN 1941 + dataset) |
| 4 | WebSearch | mobile robot Wi-Fi link outage duration measurement deployment | 10 | 4 (Haxhibeqiri 2018; Pandey 2022; O'Brien 2025; Pound 2019) |
| 5 | WebSearch | Wi-Fi 6 industrial handover latency measurements Nokia Aalborg 802.11r | 10 | 1 (Fink WCNC 2022) |
| 6 | WebSearch | 5G campus network measurement mobile robot latency handover Rischke | 10 | 2 (Rischke 2021; Natmeladze 2025) |
| 7 | WebSearch | Sossalla Rischke "Private 5G Solutions for Mobile Industrial Robots" handover | 10 | 0 |
| 8 | WebSearch | Haxhibeqiri Wi-Fi mobile robots factory roaming measurements | 10 | 0 |
| 9 | WebSearch | IEEE 802.11s mesh mobile robots experimental evaluation industrial | 10 | 0 peer-reviewed opened (Jarchlo snippet; preprints) |
| 10 | WebSearch | 5G standalone private network handover interruption time measurement experimental | 10 | 0 (cross-border roaming paper; not factory) |
| 11 | WebSearch | Lackner Hermann Kuhn Palm 5G handover mobile robots measurement | 10 | 0 |
| 12 | WebSearch | Ansari "Performance of 5G Trials for Industrial Automation" Electronics 2022 | 10 | 1 (Ansari 2022) |
| 13 | WebSearch | Mishra Shin Arbaugh empirical analysis IEEE 802.11 MAC layer handoff process latency | 10 | 1 (Mishra 2003, foundational) |
| 14 | WebSearch | Chiavassa Scanzio Cena Wi-Fi moving equipment industrial roaming WFCS 2025 | 17 | 0 |
| 15 | WebSearch | 802.11r fast BSS transition measured roaming delay experimental testbed milliseconds | 10 | 0 |
| 16 | WebSearch | 5G mobile robot AGV handover latency spike measured factory testbed n78 | 10 | 0 |
| 17 | WebSearch | sidelink measurements industrial AGV device-to-device experimental factory | 10 | 1 (Hernangómez 2024) |
| 18 | WebSearch | multi-robot ad hoc network experimental measurements packet delivery range indoor robots | 10 | 1 (Hsieh 2008, snippet) |
| 19 | WebSearch | 3GPP TR 38.901 indoor factory InF channel model measurements Jaeckel industrial 3.7 GHz | 10 | 1 (Schmieder 2020) |
| 20 | WebSearch | communication-aware multi-robot connectivity maintenance real robot experiments measured signal strength | 10 | 0 peer-reviewed (Yang 2024 preprint) |
| 21 | WebSearch | Tardioli real-time wireless multi-hop protocol robots tunnel experiments latency | 10 | 1 (Tardioli JFR 2019) |
| 22 | WebSearch | Fré Erman Di Martino data shower Wi-Fi 4 Wi-Fi 6 5G SA production assembly lines measurements | 10 | 1 (Fré 2023, title only) |
| 23 | WebSearch | Kampen Fojcik Cupek Stoj requirements wireless networks AGV communication industry measurements | 10 | 1 (Kampen 2021) |
| 24 | WebSearch | UWB robot-to-robot communication ranging measured warehouse multi-robot experimental | 10 | 0 (all preprints) |
| 25 | WebSearch (extended) | industrial private 5G handover mobile robot measured interruption user plane milliseconds IEEE | 9 | 1 (Sathya 2026, vendor) |
| 26 | WebSearch | roaming time 802.11k 802.11v 802.11r measured mobile robot industrial Wi-Fi experiment | 10 | 1 (Sudhakaran WFCS 2023) |
| 27 | WebSearch | Cena Scanzio Valenzano Wi-Fi seamless redundancy experimental industrial mobile | 10 | 0 used (Cena TII 2018, static, snippet; preprint) |
| 28 | WebSearch | IEEE 802.15.4 TSCH mobile nodes AGV industrial experimental handover packet delivery | 10 | 0 (preprints; Pettorali TMC 2024 snippet only) |
| 29 | WebSearch | Ohori Itaya Kojima wireless link quality AGV factory measurement WPMC | 10 | 0 used (Ohori WPMC 2021 record only) |
| 30 | WebSearch | Tanghe industrial indoor channel large-scale temporal fading 900 2400 5200 MHz path loss | 10 | 1 (Tanghe 2008, foundational) |
| 31 | WebSearch | AGV Wi-Fi disconnection factory logs Paek Hyundai 2026 | 14 | 0 |
| 32 | WebSearch | warehouse autonomous mobile robots Wi-Fi connectivity loss statistics fleet measurement study | 10 | 0 |
| A1 | Semantic Scholar API | DOI:10.1155/2018/3918302 (metadata, OA link) | 1 | 0 (located full text) |
| A2 | OpenAlex API | doi:10.1155/2018/3918302 | 1 | 0 |
| A3 | OpenAlex API | search=AGV communication sensor measurement datasets | not parsed (free-budget notice) | 0 |
| A4 | arXiv API | id_list=2301.03364 | 1 | 0 (confirmed IEEE ComMag version) |
| A5 | Crossref API | DOI lookups for ISCC 2022, IEEE Access 2021, Electronics 2022, WiMob 2021, ComMag 2024 | 5 (2 rate-limited) | 0 |
| A6 | Crossref API | title queries: Pound; Bluetooth mesh logistics; Tardioli tunnels; Pandey Wi-Fi robots; Schmieder EuCAP | 2 per query (2 rate-limited) | 0 (venue confirmation) |
| A7 | Crossref API | retraction and update checks for 24 DOIs (listed in the records) | 24 | 0 |
| A8 | Semantic Scholar API | forward citations of 10.1155/2018/3918302 | 28 | 1 (Poberezkin 2022) |
| A9 | Semantic Scholar API | forward citations of 10.1109/WCNC51071.2022.9771995 | 8 | 2 (Segura 2024; Kabacı 2025) |
| A10 | Semantic Scholar API | DOI lookups: ACCESS.2024.3404870, ACCESS.2025.3587452, ACCESS.2026.3680727 (ns-3 [SIM]), s10015-022-00792-5, s13638-026-02590-0 ([SIM]) | 5 | 0 further |

Citation chasing:
- Backward:
  - from Bae/Bang to Kampen 2021, Ohori WPMC 2020 (not opened) and Ostrowski & Szulewski 2015 (not opened);
  - from Arendt 2025 to Sossalla 2022, Ansari 2022, Fré 2023, Kehl et al. Electronics 2022 (not opened) and Meira et al. Sensors 2023 (not opened);
  - from Fink WCNC 2022 to Fink EW 2021 and Mogensen VTC 2019 (not opened).
- Forward: A8 and A9.

Where we stopped:
- **Outage frequency and duration:** queries #31 and #32 in a row added no relevant paper. Stopped.
- **Robot-to-robot range, UWB, 802.15.4:** #24 and #28 added no peer-reviewed measured factory paper. Stopped.
- **Wi-Fi roaming interruption:** #14 and #15 added nothing. #26 then added one abstract-only paper, and the strand was stopped there.
- **Private-5G handover:** #10 and #11 added nothing, and #16 added nothing. One last extended search (#25) found the vendor-authored Sathya 2026, after which this strand was stopped.

Databases and sites we could not reach or did not query:
- IEEE Xplore search, ACM Digital Library, ScienceDirect and Google Scholar were not queried directly; no tool access. One open-access IEEE Access PDF was downloaded directly.
- SpringerLink article pages: HTTP 503.
- Wiley / Hindawi: 403 (the Ghent repository copy was used instead).
- core.ac.uk: 403. DOAJ: 403. Nokia Bell Labs: 403. vbn.aau.dk (EW 2021 PDF): 403.
- Reutlingen University repository: connection refused. TU Dresden research portal: 503.
- OpenAlex: shared free budget, used sparingly.
- Crossref: intermittent HTTP 429, retried successfully.
