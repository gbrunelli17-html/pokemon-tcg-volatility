<p align="center"><img src="icon.png" width="120"></p>

<h1 align="center">Pokémon TCG Price Volatility</h1>

<p align="center">Are new Pokémon sets more volatile than old ones? Finding out with real price data.</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-7C3AED?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/pandas-7C3AED?style=for-the-badge&logo=pandas&logoColor=white" alt="pandas">
  <img src="https://img.shields.io/badge/matplotlib-7C3AED?style=for-the-badge" alt="matplotlib">
  <img src="https://img.shields.io/badge/py7zr-7C3AED?style=for-the-badge" alt="py7zr">
  <img src="https://img.shields.io/badge/status-in%20progress-34D399?style=for-the-badge" alt="status: in progress">
  <a href="https://tcgcsv.com"><img src="https://img.shields.io/badge/data-TCGCSV-34D399?style=for-the-badge" alt="data: TCGCSV"></a>
</p>

## Table of Contents

- [The question](#the-question)
- [Data](#data)
- [How it works](#how-it-works)
- [Progress](#progress)
- [Early findings](#early-findings)
- [Results](#results)
- [Project structure](#project-structure)
- [How to run it](#how-to-run-it)
- [About me](#about-me)

## The question

**Are new Pokémon TCG sets more volatile than old ones?**

When a new set comes out, card prices seem to jump around a lot before they settle down. I want to find out if that's actually true in the data, or if it just feels that way.

## Data

Daily TCGplayer market prices from [TCGCSV](https://tcgcsv.com), a free site that posts TCGplayer's price data every day.

- **Set list and card info** come from TCGCSV's live data (one request per set).
- **Price history** comes from TCGCSV's daily price archive, which goes back to February 8, 2024. Each day is one compressed `.7z` file of about 4 MB that holds every card game TCGplayer sells, so my code pulls out just the Pokémon sets it needs.
- **Time window:** 60 days, October 2 to November 30, 2026.

The downloaded data isn't stored in this repo. The code pulls it fresh, so anyone can rerun it.

I followed TCGCSV's usage rules: every request sends a User-Agent, the code waits 100 ms between requests, and each archive file gets downloaded once and saved, never downloaded again.

## How it works

```mermaid
flowchart LR
    A[Pull set list] --> B[Download 60 days of prices]
    B --> C[Remove sealed product and penny cards]
    C --> D[Measure volatility per card]
    D --> E[Compare new vs old sets]
    E --> F[Chart results]

    classDef step fill:#7C3AED,stroke:#34D399,stroke-width:2px,color:#FFFFFF
    class A,B,C,D,E,F step
    linkStyle default stroke:#34D399,stroke-width:2px
```

**How I measure volatility:** for each card, I take its daily percent change in price, then find the standard deviation of those changes. That's how spread out the daily moves are. A card that goes $10, $12, $9, $13 gets a high number. A card that goes $10, $10.10, $9.95 gets a low one. Each set's score is the median of its cards, so one glitchy card can't throw off the whole set.

A few rules keep the data honest:
- **Sealed product is removed.** Booster boxes, tins, and Elite Trainer Boxes aren't single cards. A product counts as a card only if it has a card number (like `284/217`).
- **Cards under $2 are removed.** A 13-cent card moving to 17 cents is a 30% "swing," which is noise, not real volatility.
- **Each print version is tracked separately.** A card's Normal and Reverse Holo versions have different prices, so mixing them would create fake price jumps.

## Progress

- [x] Pull the full list of Pokémon sets and their release dates
- [x] Get 60 days of price history for one set (ME: Ascended Heroes)
- [x] Clean it up (remove sealed product and cards under $2)
- [x] Measure how much each card's price swings
- [ ] Run it on every real set (skipping promos, trainer kits, and other non-sets)
- [ ] Compare newer sets to older ones
- [ ] Chart the results

## Early findings

These are from one set so far: **ME: Ascended Heroes** (released January 30, 2026), October 2 to November 30, 2026.

- The set has 620 products. 575 are single cards and 45 are sealed product.
- Only 70 of its 613 card versions are worth $2 or more. Almost everything in a set is cheap.
- A typical $2+ card moved about **4.7% a day**.

**Cheaper cards bounce more.** The most volatile cards that passed the $2 filter were all barely over $2, while the big chase cards hardly moved:

| Card | Price (Nov 30) | Daily volatility |
| --- | --- | --- |
| Fezandipiti ex 142/217 (Holofoil) | $3.43 | 17.1% |
| Medicham 241/217 (Holofoil) | $2.74 | 11.8% |
| Mega Eelektross ex 266/217 (Holofoil) | $2.58 | 10.0% |
| Pikachu ex 276/217 | $524.29 | 1.6% |
| Mega Gengar ex 284/217 | $521.46 | 1.5% |
| Mega Dragonite ex 290/217 | $360.82 | 1.0% |

This matters for the final comparison. The $2 cutoff changes the answer, so I use the same cutoff for every set to keep it fair.

**Spikes can fake volatility.** Before the price filter, the "most volatile" card was N's Reshiram (Energy Symbol Pattern). It sat around $0.31 for a month, jumped to $1.01 overnight on November 8, then slid back to $0.29. That's most likely one odd sale, not real market movement.

## Results

Results are coming once the analysis is done.

<!-- ![Results chart](results.png) -->

## Project structure

```
pokemon-tcg-volatility/
├── .gitignore         # keeps the venv and downloaded data out of the repo
├── README.md
├── icon.png
├── requirements.txt   # libraries the project needs
└── Steps/
    ├── step1.py       # pulls the list of every Pokémon set
    ├── step2.py       # pulls today's prices for one set and matches them to card names
    ├── step3.py       # downloads 60 days of price archives and builds one set's price history
    └── step4.py       # removes sealed product and penny cards, measures each card's volatility
```

## How to run it

```
python3 -m venv .venv
source .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
python Steps/step1.py
python Steps/step2.py
python Steps/step3.py
python Steps/step4.py
```

Run everything from the main project folder, not from inside `Steps/`. Downloaded data gets saved to a `tcgcsv_cache/` folder there.

Heads-up: the first time you run `step3.py`, it downloads about 60 archive files (around 250 MB). After that, it reuses what it already downloaded.

Built with Python, requests, pandas, matplotlib, and py7zr.

## About me

Built by [Gio Brunelli](https://github.com/gbrunelli17-html), a high school senior interested in economics and data science. I'm building this one step at a time to learn how to work with real data.
