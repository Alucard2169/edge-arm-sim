# Study notes: two papers on fleet control and task allocation

Both papers opened and were read in full on 2026-12-25. Both are from 2020, older than the 2021–2026 window of the thesis rule; they are used here because the owner named them. Numbers are quoted only from the text read. Values read off a plot are marked "about".

## 1. De Ryck, Versteyhe, Debrouwere: AGV control review (2020)

**Source:** "Automated Guided Vehicle Systems, State-of-the-Art Control Algorithms and Techniques", *Journal of Manufacturing Systems*, 2020. The copy read is the authors' preprint from KU Leuven's repository (dated 6 December 2019), so it may differ slightly from the published text.

**Problem.** Almost every AGV fleet in use is run by one central controller. The authors see a trend towards decentralised fleets, where vehicles make their own decisions, for flexibility, robustness and scale. They want a map of the algorithms for each part of fleet control.

**Method.** A narrative review of about 138 references, with no search method reported (no databases, search terms or counts). Fleet control is split into five core tasks: task allocation, localisation, path planning, motion planning (collisions, deadlocks, zone control) and vehicle management (battery, errors). For each, the authors judge which methods suit a decentralised fleet.

**Main results.** These are judgements, not measurements; the paper reports no experiment and no performance numbers.
- Central control finds the best plan for small fleets but scales badly, and the central computer is a single point of failure (their Table 1).
- For task allocation they favour sequential single-item auctions, plus a consensus step in which vehicles swap tasks, plus local optimisation of each vehicle's own task list.
- An auction can use a "floating" auctioneer, which removes the single point of failure.
- A vehicle that accepts several tasks at once holds a local task list. It can then hand tasks to neighbours if it fails or must charge.
- Battery and resource management is little studied, yet it affects performance.
- Change will be gradual: hybrid central/decentral systems first.

**Limits.** No data. Robustness gains are asserted, not measured. Failure of the controller or of Wi-Fi is never quantified. The review is not systematic.

## 2. Nayak et al.: decentralised task allocation under imperfect communication (IEEE RA-L 5(2), 2020, pp. 572–579)

**Problem.** How do five decentralised task allocation algorithms cope when messages between robots are lost? The algorithms are CBAA, ACBBA, DHBA, HIPC and PI.

**Method.**
- Simulated UAV teams (ROS), modelled as point robots: 5–10 agents on a 100 × 100 map, with targets in 1–4 clusters. Each agent runs its algorithm every 0.1 s.
- **Two scenarios:** visit known targets; search for unknown targets and then visit them.
- **Three loss models:**
  - Bernoulli: each message is received with probability p, 10 levels;
  - Gilbert-Elliot: good and bad states, so losses come in bursts, 9 levels;
  - Rayleigh fading plus path loss: messages drop below a power threshold, 6 levels.
- **Measures:** the longest distance flown by any agent (proportional to mission time) and the most messages sent by any agent.
- **Runs:** 50 random instances per level, so 2,500, 2,250 and 1,500 runs per scenario for the three models.
- Settings were tuned on 10 separate runs with perfect communication. Pairs were compared with Wilcoxon signed-rank tests at 5%.

**Main results.**
- **Visit scenario:** ACBBA flies the least distance at high communication (Bernoulli and Rayleigh). Under Gilbert-Elliot it trades off against PI, which sends fewer messages. At low communication ACBBA and PI do best.
- **Search and visit:** ACBBA (less distance) trades off against CBAA (fewer messages) at high communication. CBAA is generally best at low communication.
- **Graceful decline (read off their Fig. 8, about):** in the visit scenario, the mean longest distance stays at about 70–110 units across most loss levels, and rises to about 200–300 with no communication (Bernoulli p = 0).
- The text gives no numeric gaps between algorithms; results are plots and significance grids.

**Limits.**
- **No central controller is compared,** so the paper says nothing about central versus decentral.
- Losses are random message drops in a full mesh, not a controller or access point going down.
- A one-off mission with a fixed set of tasks: no continuous order stream and no throughput measure.
- Robots never break. Settings were tuned only at perfect communication. Many pairwise tests were run with no stated correction for multiplicity.

## What this means for the headroom check

- Neither paper measures how much a decentralised fleet gains when a warehouse controller or its Wi-Fi fails. De Ryck asserts the gain; Nayak compares only decentralised methods with one another.
- De Ryck's "local task list" is close to our C1 (preloaded queue). Nayak's graceful decline until communication is near zero suggests short outages matter less than long ones. Our sweep tests that directly.

## Terms to know

- **AGV / AMR:** automated guided vehicle (fixed paths) / autonomous mobile robot (free navigation).
- **Fleet manager (central controller):** the computer that assigns tasks for the whole fleet. **Single point of failure:** a part whose failure stops everything.
- **Task allocation; SR-ST-IA:** who does which task. Gerkey and Matarić's simplest case: single-robot tasks, one task per robot at a time, assigned instantly.
- **Static vs dynamic allocation:** whether a given task can later move to another robot.
- **Auction (market-based):** robots bid their cost and the best bid wins. Sequential single-item: one task at a time. Combinatorial: bids on bundles.
- **Consensus step:** robots exchange winning bids until each task has one winner. **Marginal cost bid:** the extra cost of adding a task to a robot's list.
- **CBAA / CBBA / ACBBA:** consensus-based auction (one task) / bundle version / asynchronous bundle version.
- **Gilbert-Elliot model:** a good/bad two-state channel that loses messages in bursts. **Rayleigh fading:** random fading from multipath reflections.
- **Min-max objective:** minimise the worst robot's cost. **Wilcoxon signed-rank test:** a paired test that does not assume normal data.

## Five questions to test yourself

1. **Why does neither paper answer our question?** De Ryck has no measurements. Nayak never compares with a central controller and never models a controller or access point outage.
2. **What does a consensus step add to an auction?** Without it, robots that missed messages can win the same task. Under message loss two robots may visit the same target (Nayak, Fig. 1).
3. **Bernoulli vs Gilbert-Elliot?** Bernoulli drops each message independently. Gilbert-Elliot switches between all-received and all-lost states, so losses come in bursts, like a Wi-Fi dead spot.
4. **Which De Ryck idea is close to our C1?** A vehicle accepting several tasks at once (a local task list), which it can work through, or hand to neighbours when it fails.
5. **Why is "longest distance flown" a mission-time measure, and why does it not fit a warehouse?** At constant speed the furthest-flying agent finishes last. A warehouse has orders arriving all shift, so throughput and lateness matter, not the time to finish a fixed set.
