// Browser implementation of the repository's propagation rules.
"use strict";

globalThis.SudokuModel = (() => {
    const cells = Array.from({length: 81}, (_, i) => i);
    const digits = Array.from({length: 9}, (_, i) => i + 1);
    const unit = make => digits.map((_, n) => digits.map((_, i) => make(n, i)));
    const rows = unit((r, c) => 9 * r + c);
    const cols = unit((c, r) => 9 * r + c);
    const boxes = unit((b, i) => 27 * Math.floor(b / 3) + 3 * (b % 3) + 9 * Math.floor(i / 3) + (i % 3));
    const units = [...rows, ...cols, ...boxes];
    const peers = cells.map(cell => [...new Set(units.filter(u => u.includes(cell)).flat())].filter(c => c !== cell));
    const digitBit = digit => 1 << (digit - 1);
    const digitsOf = mask => digits.filter(digit => mask & digitBit(digit));
    const size = Array.from({length: 512}, (_, mask) => digitsOf(mask).length);
    const stats = masks => ({open: masks.filter(m => size[m] > 1).length,
        total: masks.reduce((sum, m) => sum + size[m], 0)});
    const overlaps = boxes.flatMap(box => [...rows, ...cols].flatMap(line => {
        const common = box.filter(cell => line.includes(cell));
        if (!common.length) return [];
        return [[box, line], [line, box]].map(([from, to]) => ({
            inside: from.filter(cell => common.includes(cell)),
            outside: from.filter(cell => !common.includes(cell)),
            targets: to.filter(cell => !common.includes(cell)),
        }));
    }));

    function normalize(text) {
        const cleaned = text.replace(/\s/g, "").replace(/0/g, ".");
        if (!/^[.1-9]{81}$/.test(cleaned)) throw new Error("Enter 81 characters. An empty cell is a dot or 0.");
        return cleaned;
    }

    const initial = givens => Array.from(normalize(givens), ch => ch === "." ? 511 : digitBit(Number(ch)));

    function singles(masks) {
        let changed;
        do {
            changed = false;
            for (const cell of cells) {
                const bit = masks[cell];
                if (!bit) return false;
                if (size[bit] !== 1) continue;
                for (const peer of peers[cell]) {
                    if (!(masks[peer] & bit)) continue;
                    masks[peer] &= ~bit;
                    changed = true;
                }
            }
            for (const group of units) for (const digit of digits) {
                const bit = digitBit(digit);
                const places = group.filter(i => masks[i] & bit);
                if (!places.length) return false;
                if (places.length === 1 && masks[places[0]] !== bit) {
                    masks[places[0]] = bit;
                    changed = true;
                }
            }
        } while (changed);
        return true;
    }

    function supports(options) {
        // The number of bits in "used" determines the next position.
        const memo = new Int8Array(512).fill(-1);
        function canFinish(used) {
            const index = size[used];
            if (index === options.length) return true;
            if (memo[used] >= 0) return memo[used] === 1;
            for (let bits = options[index] & ~used; bits; bits &= bits - 1) {
                const bit = bits & -bits;
                if (canFinish(used | bit)) {
                    memo[used] = 1;
                    return true;
                }
            }
            memo[used] = 0;
            return false;
        }
        if (!canFinish(0)) return null;
        let prefixes = new Set([0]);
        return options.map(mask => {
            const next = new Set();
            let support = 0;
            for (const used of prefixes) for (let bits = mask & ~used; bits; bits &= bits - 1) {
                const bit = bits & -bits;
                if (canFinish(used | bit)) {
                    support |= bit;
                    next.add(used | bit);
                }
            }
            prefixes = next;
            return support;
        });
    }

    function stronger(masks) {
        let before;
        do {
            before = stats(masks).total;
            for (const {inside, outside, targets} of overlaps) {
                const union = group => group.reduce((mask, i) => mask | masks[i], 0);
                const outsideMask = union(outside);
                const insideMask = union(inside);
                if ((outsideMask | insideMask) !== 511) return false;
                const locked = insideMask & ~outsideMask;
                for (const i of targets) masks[i] &= ~locked;
            }
            for (const group of units) {
                const order = group.slice().sort((i, j) => size[masks[i]] - size[masks[j]]);
                const support = supports(order.map(i => masks[i]));
                if (!support) return false;
                order.forEach((i, j) => { masks[i] = support[j]; });
            }
            if (!singles(masks)) return false;
        } while (stats(masks).total < before);
        return true;
    }

    function trace(givens) {
        const raw = initial(givens);
        const simple = raw.slice();
        if (!singles(simple)) throw new Error("The single-candidate rules found a contradiction.");
        const strong = simple.slice();
        if (!stronger(strong)) throw new Error("The stronger rules found a contradiction.");
        return [raw, simple, strong];
    }

    function removeLabels(masks, labels) {
        const result = masks.slice();
        for (const label of labels) {
            const [, row, col, digit] = /^r([1-9])c([1-9])=([1-9])$/.exec(label);
            const cell = 9 * (Number(row) - 1) + Number(col) - 1;
            result[cell] &= ~digitBit(Number(digit));
        }
        return result;
    }

    function archive(entry) {
        const domains = trace(entry.givens);
        const [, simple, strong] = domains;
        const expected = entry.strongDomains
            ? entry.strongDomains.map(list => list.reduce((mask, d) => mask | digitBit(d), 0))
            : removeLabels(simple, entry.ruleRemoved);
        if (stats(strong).open !== entry.expectedStrong || strong.some((mask, i) => mask !== expected[i])) {
            throw new Error("Browser propagation differs from the archived result.");
        }
        if (!entry.proof) return [...domains, removeLabels(strong, entry.baseZeros)];
        const conditioned = strong.slice();
        for (const batch of entry.conditioning) for (const [cell, digit] of batch) {
            conditioned[cell] &= ~digitBit(digit);
        }
        const activeTotal = conditioned.reduce((total, mask) => total + (size[mask] > 1 ? size[mask] : 0), 0);
        if (activeTotal !== entry.conditionedCount) throw new Error("LP preprocessing differs from the certificate.");
        return [...domains, conditioned, initial(entry.solution)];
    }

    function countSolutions(givens, budget = 5000) {
        let nodes = 0;
        let found = 0;
        let capped = false;
        function visit(masks) {
            if (nodes >= budget) {
                capped = true;
                return;
            }
            nodes++;
            if (!singles(masks)) return;
            let cell = -1;
            for (const i of cells) {
                if (size[masks[i]] > 1 && (cell < 0 || size[masks[i]] < size[masks[cell]])) cell = i;
            }
            if (cell < 0) {
                found++;
                return;
            }
            for (const digit of digitsOf(masks[cell])) {
                const next = masks.slice();
                next[cell] = digitBit(digit);
                visit(next);
                if (found >= 2 || capped) return;
            }
        }
        visit(initial(givens));
        return {found, nodes, capped};
    }

    return {normalize, digitsOf, digitBit, stats, peers, trace, archive, countSolutions};
})();
