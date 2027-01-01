# Research tool: read-only vote-gap extraction

Absolute vote totals are not displayed by Maxim's competition pages, but the data the site sends to your browser includes an **adjacent-rank gap** (`voteGapToAdjacentRank`) for each competition a profile is entered in. This snippet reads that field for a list of public profile IDs and prints the surrounding rank blocks. It was used to produce the [January 1, 2027 gap map](../docs/paradise-in-frame.md#vote-gap-map-january-1-2027).

## Safety notes

- **Read-only.** It only fetches pages Maxim already sends to a visitor's browser. It does not vote, contact anyone, or change anything.
- **Never share HAR files, cookies, tokens, or account identifiers.** The raw payload contains account-related fields; share only the gap numbers you extract.
- Gaps are relative differences between adjacent ranks, **not vote totals**. A contestant in multiple competitions returns multiple blocks; match the block by round size/rank.
- Use on your own browser session, at a reasonable pace. Respect the site's terms.

## Instructions (Chrome/Edge)

1. Open a public profile on photography.maxim.com.
2. Press F12, open the **Console** tab.
3. Paste the snippet, press Enter.
4. Copy the output; record the date/time and which block corresponds to which competition.

```js
(async () => {
  // Public profile IDs from leaderboard URLs (photography.maxim.com/t/<ID>).
  // Replace with the pool you are tracking.
  const ids = {
    bykanieshhh: 'SH8YX5ZL', igzakt: 'FVQNUSLC', Catrinea28: 'L8GDLY99',
    Biljana: 'ALATUFKK', Trinity: 'G6QHDU7J', Rebecca: '7QHB4QCR',
    Heather: 'RHDFU6P7', Clayton: '5AGMDZQE', Samuel: 'AUK9F5EF',
    NotHuman: 'XXJXRD2W', DaveSterling: '5WT75ULK',
    MonicaAutumn: 'CYAHHX7D', Thessinite: 'C43KW97Q'
  };
  const out = {};
  for (const [name, id] of Object.entries(ids)) {
    const txt = await (await fetch('/profile/competitions?fid=' + id, { headers: { 'RSC': '1' } })).text();
    const blocks = [];
    let i = -1;
    while ((i = txt.indexOf('voteGapToAdjacentRank', i + 1)) >= 0) {
      blocks.push(txt.slice(Math.max(0, i - 220), i + 40).replace(/\\"/g, '"'));
    }
    out[name] = blocks;
  }
  console.log(JSON.stringify(out, null, 2));
})();
```

## Interpreting results

- `voteGapToAdjacentRank` is the gap to the rank above (verified Jan 1, 2027: the 1st/2nd pair showed the same 226 value from both profiles, and the full chain summed consistently).
- Chaining gaps down the leaderboard gives each contestant's relative distance behind 1st.
- `shouldRevealRankings: false` indicates a hidden round; gaps there may not correspond to a visible leaderboard.
- Record snapshots append-only with date/time; gaps move as votes arrive.
