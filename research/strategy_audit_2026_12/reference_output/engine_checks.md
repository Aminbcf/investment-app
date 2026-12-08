A. Start Fresh with the live configuration, then restart the app
   holdings after Start Fresh: 0
   holdings after restart: 5
   demo value 16532.9 demo unrealized P&L 1302.4
   stance: REINVESTING_GAINS | base: 100.0 | added from gains: 325.6 | total budget: 425.6

B. FIRST_START with the live config (EUR 100/month, balanced)
   stance: FIRST_START reserve% 20.0 max_single_position_pct 40.0
   LIVRET-A   Livret A / LDDS  reserve         EUR   20.00  tranche1  20.00 tranche2   0.00
   MTA.PA     Assurance-Vie    core_rebalance  EUR   20.00  tranche1  10.00 tranche2  10.00
   HLT.PA     PEA              core_rebalance  EUR   25.00  tranche1  12.50 tranche2  12.50
   ESE.PA     PEA              core_rebalance  EUR   20.00  tranche1  10.00 tranche2  10.00
   IQQI.DE    CTO              core_rebalance  EUR    5.00  tranche1   2.50 tranche2   2.50
   4GLD.DE    CTO              core_rebalance  EUR   10.00  tranche1   5.00 tranche2   5.00

C. Same gain counted every month (REINVESTING_GAINS uses cumulative unrealized P&L)
   2027-01: base 100 + gain slice 2500 = total 2600 (stance REINVESTING_GAINS)
   2027-02: base 100 + gain slice 2500 = total 2600 (stance REINVESTING_GAINS)
   2027-03: base 100 + gain slice 2500 = total 2600 (stance REINVESTING_GAINS)

D. Tactical candidate wrapper labelling for instruments not yet held
   tactical 4GLD.DE  labelled wrapper=PEA    EUR 340.36
   tactical MTA.PA   labelled wrapper=PEA    EUR 297.82
   tactical VOO      labelled wrapper=PEA    EUR 297.82

E. HOLD_PROTECT when the portfolio is at a loss
   stance: HOLD_PROTECT reserve%: 60.0 reserve EUR: 60.0 invested EUR: 40.0
