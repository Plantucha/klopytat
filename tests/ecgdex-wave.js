/* Copyright 2026 Michal Planicka
   SPDX-License-Identifier: Apache-2.0
   The direction rule of Tepna, copied from ecgdex-dsp.js at commit 796900c536. tests/direction_test.py compares tools/direction.py with it. */
  const EC_BEAT_AROUND_SEC = 0.2; // each side of the beat, for its local median
  const EC_BEAT_DOWN_SEC = 0.06; // each side of the index, for the reach of the wave
  const EC_WAVE_TURN = 3; // the ratio from which the main wave clearly points down
  /* The ratio below which a block clearly points up. It is not 1: the detectors also find beats in noise, on positive
     lobes, and a block of noise alone reads 0.74 to 1.11. At a limit of 1 such a block outvoted a whole inverted night. */
  const EC_WAVE_UP = 0.7;
  const EC_WAVE_BLOCK_SEC = 600;
  const EC_WAVE_BLOCK_BEATS = 60; // a block with fewer beats has no vote
  /** @param {Int16Array|Float32Array|Float64Array} int16 @param {ArrayLike<number>} idx @param {number} fs */
  function mainWaveDirection(int16, idx, fs) {
    const N = int16.length,
      around = Math.round(EC_BEAT_AROUND_SEC * fs),
      reach = Math.max(2, Math.round(EC_BEAT_DOWN_SEC * fs)),
      mid = (list) => list.sort((a, b) => a - b)[list.length >> 1];
    /** @type {number[]} */
    const all = [];
    /** @type {number[][]} */
    const blocks = [];
    for (let k = 0; k < idx.length; k++) {
      const c = Math.round(idx[k]);
      if (!(c >= 0 && c < N)) continue;
      const m = mid(int16.slice(Math.max(0, c - around), Math.min(N, c + around + 1)));
      let lo = m,
        hi = m;
      for (let i = Math.max(0, c - reach); i <= Math.min(N - 1, c + reach); i++) {
        if (int16[i] < lo) lo = int16[i];
        if (int16[i] > hi) hi = int16[i];
      }
      if (lo === hi) continue; // a flat stretch has no wave, so it has no direction
      const r = (m - lo) / Math.max(1, hi - m); // 1 µV is one count: a wave with nothing above it stays finite
      all.push(r);
      const b = Math.floor(c / (EC_WAVE_BLOCK_SEC * fs));
      (blocks[b] = blocks[b] || []).push(r);
    }
    const votes = blocks.filter((b) => b && b.length >= EC_WAVE_BLOCK_BEATS).map(mid);
    const down = votes.filter((r) => r >= EC_WAVE_TURN).length,
      up = votes.filter((r) => r < EC_WAVE_UP).length;
    const ratio = all.length ? mid(all) : null;
    const reason = ratio == null ? 'no-beat-to-read' : down && up ? 'main-wave-direction-changes' : ratio >= 1 && ratio < EC_WAVE_TURN ? 'main-wave-direction-not-clear' : null;
    return { ratio, turnedOver: reason == null && ratio != null && ratio >= EC_WAVE_TURN, reason, beats: all.length, blocksDown: down, blocksUp: up };
  }
  /** The block that both exports write. @param {any} w `mainWave` of a result */
  function mainWaveExport(w) {
    if (!w) return null;
    return { downOverUp: w.ratio == null ? null : +w.ratio.toFixed(2), turnedOver: w.turnedOver, reason: w.reason, nBeats: w.beats };
  }
  /** The samples with the opposite sign. −32768 has no opposite in 16 bits, so it becomes 32767. */
  function oppositeSamples(int16) {
    const y = int16.slice();
    for (let i = 0; i < y.length; i++) y[i] = y[i] === -32768 ? 32767 : -y[i];
    return y;
  }
module.exports = { mainWaveDirection, oppositeSamples };
