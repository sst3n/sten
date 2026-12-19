# Where tennis betting edges come from (research notes)

From tennis betting guides, podcasts and published research. I couldn't watch videos, so this is based on
written sources and search results. Each idea maps to something this tool measures on real data
(`reports/report.md`), so you can check whether it holds up instead of taking it on trust.

| Idea | What the sources say | How strong | Where to look in the report |
|---|---|---|---|
| **Price is everything** | Value = your probability higher than the one the odds imply. You don't win by picking winners; you win by getting the right price. | Core principle | `EV%` column in picks |
| **Soft book vs sharp line** | Pinnacle (2–4% margin) is the benchmark; soft books (5–7%) are slower to move. Betting soft books when they beat Pinnacle's price was +3.8% ROI over 14 football seasons. | Best-supported edge, but books limit winners | Backtest "model + Pinnacle blend" |
| **Closing line value (CLV)** | Beating the closing price is a better sign of skill than short-run win rate, and tends to show as profit over roughly 500+ bets. | Widely used | `avg_CLV%` in every backtest |
| **Left-handers** | Real but shrinking: bigger in men than women, smaller at higher levels, not driven by surface. Explained by opponents rarely facing lefties. No study checks whether bookmakers already price it in. | Effect real; betting edge **unproven** | `LEFTY vs RIGHTY` tables, `lefty` coefficients |
| **Surface form** | Use surface records, not overall ranking. | Real; mostly priced in | `selo_diff` coefficient |
| **Fatigue / injury / schedule** | Said to be underrated by casual bettors. | Plausible | `FATIGUE`, `RUST` tables |
| **Favourite-longshot bias** | Heavy favourites said to give better value than big underdogs. Claimed, not cited. | Unverified for tennis | `FAVOURITE-LONGSHOT` tables |
| **Best-of-5** | Favourites convert more often over 5 sets. | Real; mostly priced in | `elo_bo5`, `BEST-OF-5` table |
| **Line shopping** | Always take the best available price across books. | Free money vs not doing it | Compare `Max` vs `B365` backtests |

## Caveats
- Profit claims from tipsters and podcasts (e.g. "17% ROI over 7,000 bets") are self-reported and unverified.
- Academic work warns that many "market inefficiencies" disappear once you account for testing lots of ideas
  and keeping the ones that look good by chance. A table row needs `vs_market_pp` bigger than `±2se_pp`
  before it means anything.
- Soft books, likely including Vivatbet, limit or close accounts that consistently beat the closing line.

## Sources
- [Tennis.com: 3 things to know before betting on tennis](https://tennis.com/news/articles/3-things-you-need-to-know-before-betting-on-tennis)
- [Tennis.com: tennis betting 101](https://tennis.com/news/articles/tennis-betting-101-the-experts-share-their-wagering-wisdom)
- [FanDuel: how to bet on tennis](https://www.fanduel.com/research/theduel/how-to-bet-on-tennis)
- [TennisNerd: tennis betting tips](https://www.tennisnerd.net/tennis-betting/best-tips-strategies)
- [Circles Off podcast: sharp bettor's tennis loophole](https://zeno.fm/podcast/circles-off-sports-betting-podcasts/episodes/how-a-sharp-bettor-exploited-a-secret-tennis-loophole)
- [Podcast: James from Tennis Pilot](https://www.buzzsprout.com/1340614/episodes/12673160-james-from-tennis-pilot)
- [Left-handedness in professional and amateur tennis (PMC)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3492260/)
- [JSSM: left-handed advantage in tennis](https://jssm.org/jssm-12-346.xml-Fulltext)
- [Fagan, Haugh & Cooper: Bayesian model with a left-handed factor](https://core.ac.uk/download/200756864.pdf)
- [ATP 2006–2015: do lefties have an advantage?](https://tondji.github.io/journal/atp-tennis-analysis-2006-2015-do-lefties-have-an-advantage.html)
- [A view from the Pinnacle](https://networked.substack.com/p/a-view-from-the-pinnacle)
- [Closing line value guide](https://tipero2.pages.dev/guides/closing-line-value)
- [Tennis Elo model vs the closing line](https://oddspapi.io/blog/tennis-elo-model-python/)
- [Applied Economics 2017: data-snooping and betting market efficiency](https://informahealthcare.com/doi/abs/10.1080/00036846.2017.1394973)
