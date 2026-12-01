"use strict";

(() => {
    const model = SudokuModel;
    const cases = new Map(SUDOKU_CASES.map(entry => [entry.id, entry]));
    const get = id => document.getElementById(id);
    const write = (id, value) => { get(id).textContent = value; };
    const elt = (tag, text, className) => {
        const node = document.createElement(tag);
        if (text !== undefined) node.textContent = text;
        if (className) node.className = className;
        return node;
    };
    const action = (label, className, handler) => {
        const button = elt("button", label, className);
        button.type = "button";
        button.addEventListener("click", handler);
        return button;
    };
    const number = new Intl.NumberFormat("et-EE");
    const local = i => `r${Math.floor(i / 9) + 1}v${i % 9 + 1}`;
    const anchorLabel = a => `r${Math.floor(a.cell / 9) + 1}c${a.cell % 9 + 1}=${a.digit}`;
    const stageSpec = {
        start: ["Etteantud", "Sisend", "Tühjal lahtril on algul kõik üheksa kandidaati. Etteantud number fikseerib ühe kandidaadi."],
        singles: ["Üksikkandidaadid", "Arvutatud brauseris", "Kui lahtris on üks kandidaat või numbril on üks võimalik koht reas, veerus või plokis, määrab see lahtri väärtuse."],
        strong: ["Tugevad reeglid", "Arvutatud brauseris", "Lukustunud kandidaadid seovad plokke ridade ja veergudega. Täissobitused kontrollivad, kas igale numbrile leidub samas üksuses korraga eri koht."],
        base: ["Baas-LP", "Arhiivist · numbriline LP", "Iga kandidaat saab kaalu vahemikus 0–1. Iga lahtri ja numbrirühma kaalude summa peab olema 1. Nullise ülempiiriga kandidaadid eemaldatakse."],
        conditioned: ["Baas-LP tingimusega", "Arhiivist · täpne tõend", "Iga märgitud kandidaadi puhul tõestab LP, et tema kaal jääb alla ühe. Sudoku lahendis peab kaal olema 0 või 1, seega saab kandidaadi eemaldada."],
        sa2: ["Adaptiivne SA-2", "Arhiivist · täpne tõend", "Ankrud lisavad valitud kandidaatide korrutised. Täpne duaaltõend sunnib kõigi valede kandidaatide kaalu nulliks."],
    };
    const sourceNames = {
        step03: "Lähtekatse", step04: "Reeglite võrdlus", step08: "LP eelaste",
        "lp_adaptive_full.json": "Täismudel", "lp_adaptive_blind.json": "Adaptiivsed ringid",
        "lp_adaptive_verified_blind.json": "Duaali tugi", certificates: "Sertifikaat",
    };
    let active;
    let levels;
    let keys;
    let stats;
    let current = 0;
    let selected = 0;
    let roundIndex = 0;
    let selectedAnchor = null;
    let networkAnchor = null;
    let runId = 0;
    let lastCustom;

    function visibleAnchors() {
        if (!active.proof || roundIndex === 0) return [];
        const labels = new Set(active.proof.rounds.slice(0, roundIndex).flatMap(r => r.added_anchors ?? []));
        return active.proof.anchors.filter(a => labels.has(anchorLabel(a)));
    }

    function cellName(i) {
        return `Rida ${Math.floor(i / 9) + 1}, veerg ${i % 9 + 1}`;
    }

    function chooseCell(i, focus = false) {
        selected = i;
        if (selectedAnchor?.cell !== i) selectedAnchor = null;
        drawBoard();
        drawAnchorList();
        if (focus) get("board").children[i].focus();
    }

    function drawBoard() {
        const now = levels[current];
        const before = levels[current - 1] ?? now;
        const removedMarks = get("show-removals").checked;
        const anchorCells = new Set(visibleAnchors().map(a => a.cell));
        const related = new Set(model.peers[selected]);
        const fragment = document.createDocumentFragment();
        now.forEach((mask, i) => {
            const values = model.digitsOf(mask);
            const removed = model.digitsOf(before[i] & ~mask);
            const given = active.givens[i] !== ".";
            const fixed = values.length === 1;
            const cell = action(undefined, "cell", () => chooseCell(i, true));
            cell.tabIndex = i === selected ? 0 : -1;
            cell.setAttribute("aria-pressed", String(i === selected));
            cell.setAttribute("aria-label", `${cellName(i)}. ${given ? "Etteantud " : "Kandidaadid "}${values.join(", ")}`);
            cell.classList.toggle("given", given);
            cell.classList.toggle("fixed", fixed && !given);
            cell.classList.toggle("near", related.has(i));
            cell.classList.toggle("anchor", anchorCells.has(i));
            if (fixed && !(removedMarks && removed.length)) {
                cell.append(elt("strong", values[0]));
            } else {
                const mini = elt("span", undefined, "mini");
                for (let d = 1; d <= 9; d++) {
                    if (mask & model.digitBit(d)) mini.append(elt("span", d, fixed ? "only" : ""));
                    else if (removedMarks && removed.includes(d)) mini.append(elt("span", d, "last"));
                    else mini.append(elt("span", ""));
                }
                cell.append(mini);
            }
            fragment.append(cell);
        });
        get("board").replaceChildren(fragment);
        get("anchor-legend").hidden = !anchorCells.size;
        const candidates = model.digitsOf(now[selected]).join(", ");
        const removed = model.digitsOf(before[selected] & ~now[selected]);
        const anchors = visibleAnchors().filter(a => a.cell === selected);
        const detail = `Kandidaadid ${candidates} · ${removed.length ? "välistati " + removed.join(", ") : "selles etapis välistusi pole"}`;
        const anchorInfo = selectedAnchor
            ? `Ankur ${selectedAnchor.digit} · ${selectedAnchor.rows} tema võrrandil on tõendis nullist erinev kordaja`
            : anchors.length ? `Ankrud valitud ringis ${anchors.map(a => a.digit).join(", ")}` : "";
        get("cell-detail").replaceChildren(elt("strong", cellName(selected)), elt("span", detail),
            ...(anchorInfo ? [elt("span", anchorInfo)] : []));
    }

    function bar(value, max, kind) {
        const track = elt("span", undefined, "bar");
        const fill = elt("i", undefined, kind);
        fill.style.width = `${100 * value / max}%`;
        track.append(fill);
        track.setAttribute("aria-hidden", "true");
        return track;
    }

    function selectStage(i, focus = false) {
        current = i;
        [...get("stages").children].forEach((btn, j) => btn.setAttribute("aria-pressed", String(j === i)));
        const [title, origin, description] = stageSpec[keys[i]];
        write("stage-name", title);
        write("stage-origin", origin);
        write("stage-description", description);
        write("board-subtitle", `${title} · vali lahter üksikasjadeks`);
        write("metric-open", stats[i].open);
        write("metric-total", stats[i].total);
        write("metric-drop", i ? stats[i - 1].total - stats[i].total : "—");
        get("prev").disabled = i === 0;
        get("next").disabled = i === keys.length - 1;
        drawBoard();
        if (focus) get("stages").children[i].focus();
    }

    function drawAnchorList() {
        if (!active.proof) return;
        const buttons = visibleAnchors().map(anchor => {
            const button = action(`${local(anchor.cell)}=${anchor.digit}`, "", () => {
                selectedAnchor = anchor;
                drawNetwork(anchor);
                chooseCell(anchor.cell, true);
                get("board").children[anchor.cell].scrollIntoView({block: "nearest"});
            });
            button.setAttribute("aria-pressed", String(selectedAnchor === anchor));
            return button;
        });
        get("anchor-list").replaceChildren(...buttons);
    }

    function selectRound(i, focus = false) {
        roundIndex = i;
        selectedAnchor = null;
        const round = active.proof.rounds[i];
        [...get("rounds").children].forEach((btn, j) => btn.setAttribute("aria-pressed", String(i === j)));
        write("round-info", `${number.format(round.rows)} võrrandit · ${number.format(round.pair_variables)} paarismuutujat`);
        drawAnchorList();
        drawBoard();
        drawNetwork(networkAnchor);
        if (focus) get("rounds").children[i].focus();
    }

    function groupName(group) {
        if (group < 81) return local(group) + " · lahter";
        const family = ["Rida", "Veerg", "Plokk"][Math.floor(group / 81) - 1];
        return `${family} ${Math.floor(group % 81 / 9) + 1} · number ${group % 9 + 1}`;
    }

    function drawNetwork(preferred) {
        const section = get("network");
        section.hidden = !active.proof || get("workspace").hidden;
        networkAnchor = null;
        if (section.hidden) return;
        const anchors = visibleAnchors();
        get("network-empty").hidden = !!anchors.length;
        get("network-content").hidden = !anchors.length;
        if (!anchors.length) return;
        networkAnchor = anchors.includes(preferred) ? preferred : anchors[0];
        const select = get("network-anchor");
        select.replaceChildren(...anchors.map(a => {
            const option = elt("option", `${local(a.cell)} = ${a.digit}`);
            option.value = anchorLabel(a);
            return option;
        }));
        select.value = anchorLabel(networkAnchor);
        drawNetworkGroups();
    }

    function drawNetworkGroups() {
        const supportOnly = get("network-support").checked;
        const select = get("network-group");
        const old = select.value;
        const equations = networkAnchor.equations.filter(row => !supportOnly || row[2] !== "0");
        const groups = new Map();
        const names = ["Lahtrid", "Reas olevad numbrid", "Veerus olevad numbrid", "Plokis olevad numbrid"];
        for (const [id, group, dual, terms] of equations) {
            const family = Math.floor(group / 81);
            if (!groups.has(family)) {
                const list = elt("optgroup");
                list.label = names[family];
                groups.set(family, list);
            }
            const option = elt("option", `${groupName(group)} · ${terms.length} paari`);
            option.value = String(id);
            groups.get(family).append(option);
        }
        select.replaceChildren(...groups.values());
        select.disabled = !equations.length;
        const row = equations.find(eq => String(eq[0]) === old)
            || equations.find(eq => eq[3].length >= 3 && eq[3].length <= 5) || equations[0];
        if (row) select.value = String(row[0]);
        drawNetworkGraph();
    }

    function goToCandidate(cell) {
        selectStage(keys.indexOf("conditioned"));
        chooseCell(cell, true);
    }

    function drawNetworkGraph() {
        const root = get("network-graph");
        const a = networkAnchor;
        const row = a.equations.find(eq => String(eq[0]) === get("network-group").value);
        if (!row) {
            root.replaceChildren();
            write("network-meta", "Selle ankru ükski võrrand ei kuulu duaali toesse.");
            write("network-caption", "Kõigi mudeli võrrandite vaatamiseks lülita filter välja.");
            return;
        }
        const [id, group, dual, terms] = row;
        const meta = get("network-meta");
        meta.replaceChildren(elt("strong", `Maatriksi rida ${id}`), elt("span", `Duaalkordaja ${dual}`));
        const graph = elt("div", undefined, "equation-graph");
        const label = `${local(a.cell)}=${a.digit}`;
        const anchor = action(undefined, "graph-node graph-anchor", () => goToCandidate(a.cell));
        anchor.append(elt("small", "Ankur"), elt("strong", label));
        const edges = elt("div", undefined, "graph-terms");
        const candidates = active.proof.candidates;
        for (const i of terms) {
            const [cell, digit] = candidates[i];
            const candidate = `${local(cell)}=${digit}`;
            const branch = elt("div", undefined, "graph-branch");
            const term = action(undefined, "graph-node graph-term", () => goToCandidate(cell));
            term.append(elt("small", "Kandidaat"), elt("strong", candidate));
            term.setAttribute("aria-label", `Paar ${label} ja ${candidate}. Ava kandidaat laual.`);
            branch.append(term);
            edges.append(branch);
        }
        if (!terms.length) {
            const branch = elt("div", undefined, "graph-branch");
            branch.append(elt("span", "Ühilduvaid kandidaate pole", "graph-node graph-term"));
            edges.append(branch);
        }
        graph.append(anchor, edges);
        root.replaceChildren(elt("p", `${groupName(group)} · ${terms.length} paarismuutujat`, "graph-group"), graph);
        write("network-caption", terms.length
            ? "Paarismuutujate summa võrdub ankru kaaluga. Kui ankur on tõene, peab selles rühmas leiduma temaga ühilduv valik."
            : "Paarismuutujate summa on 0, seega sunnib see võrrand ankru kaalu nulliks.");
    }

    function drawFootprint(showRows) {
        const p = active.proof;
        const [full, adaptive, support] = showRows ? [p.fullRows, p.adaptiveRows, p.dualRows]
            : [p.fullPairs, p.adaptivePairs, p.supportPairs];
        const rows = [["Täis-SA-2", full, "full"], ["Adaptiivne mudel", adaptive, "adapt"],
            ["Duaali toes", support, "support"]];
        get("footprint").replaceChildren(...rows.map(([label, total, kind]) => {
            const line = elt("div", undefined, "foot-row");
            line.append(elt("span", label), bar(total, full, kind), elt("span", number.format(total), "count"));
            return line;
        }));
        get("pairs-metric").setAttribute("aria-pressed", String(!showRows));
        get("rows-metric").setAttribute("aria-pressed", String(showRows));
        write("footnote", showRows ? "Duaali toes loetakse nullist erineva kordajaga võrrandid."
            : "Duaali toes loetakse paarismuutujad, mida puudutab vähemalt üks nullist erineva kordajaga võrrand.");
    }

    function drawProof() {
        get("proof").hidden = !active.proof;
        if (!active.proof) {
            get("network").hidden = true;
            networkAnchor = null;
            return;
        }
        const p = active.proof;
        drawFootprint(false);
        get("rounds").replaceChildren(...p.rounds.map((r, i) =>
            action(`${r.anchors} ankrut`, "", () => selectRound(i, true))));
        selectRound(p.rounds.length - 1);
    }

    function load(entry, domainTrace, start) {
        active = entry;
        levels = domainTrace;
        stats = levels.map(model.stats);
        keys = ["start", "singles", "strong"];
        if (entry.proof) keys.push("conditioned", "sa2");
        else if (entry.sources) keys.push("base");
        runId++;
        get("search").disabled = false;
        write("search-result", "");
        selected = Math.max(0, levels[start].findIndex(m => model.digitsOf(m).length > 1));
        get("stages").replaceChildren(...keys.map((key, i) => {
            const button = action(undefined, "stage", () => selectStage(i, true));
            button.append(elt("span", stageSpec[key][0]), bar(stats[i].total, stats[0].total),
                elt("span", stats[i].total, "count"));
            return button;
        }));
        const links = (entry.sources ?? []).map(path => {
            const key = path.split("/").find(fragment => sourceNames[fragment]);
            const link = elt("a", sourceNames[key] || "Katseandmed");
            link.href = "../" + path;
            return link;
        });
        get("sources").replaceChildren(...links);
        get("workspace").hidden = false;
        roundIndex = 0;
        selectedAnchor = null;
        selectStage(start);
        drawProof();
    }

    for (const axis of document.querySelectorAll(".axis")) {
        for (let i = 1; i <= 9; i++) axis.append(elt("span", i));
    }
    get("board").addEventListener("keydown", event => {
        const offsets = {ArrowLeft: -1, ArrowRight: 1, ArrowUp: -9, ArrowDown: 9};
        const shift = offsets[event.key];
        if (!shift) return;
        event.preventDefault();
        chooseCell((selected + shift + 81) % 81, true);
    });
    get("show-removals").addEventListener("change", drawBoard);
    get("network-anchor").addEventListener("change", ({target}) => {
        networkAnchor = visibleAnchors().find(a => anchorLabel(a) === target.value);
        drawNetworkGroups();
    });
    get("network-group").addEventListener("change", drawNetworkGraph);
    get("network-support").addEventListener("change", drawNetworkGroups);
    get("pairs-metric").addEventListener("click", () => drawFootprint(false));
    get("rows-metric").addEventListener("click", () => drawFootprint(true));
    get("prev").addEventListener("click", () => selectStage(current - 1, true));
    get("next").addEventListener("click", () => selectStage(current + 1, true));
    get("search").addEventListener("click", () => {
        const token = ++runId;
        const givens = active.givens;
        get("search").disabled = true;
        write("search-result", "Arvutan…");
        setTimeout(() => {
            if (token !== runId) return;
            const {found, nodes, capped} = model.countSolutions(givens);
            const message = found === 2 ? "Leiti vähemalt kaks lahendit"
                : capped ? `Otsingupiir, leitud lahendeid ${found}` : found === 1 ? "Täpselt üks lahend" : "Lahend puudub";
            write("search-result", `${message} · ${number.format(nodes)} otsingusõlme`);
            get("search").disabled = false;
        }, 25);
    });
    get("case-select").addEventListener("change", ({target}) => {
        get("custom").hidden = target.value !== "custom";
        if (target.value === "custom") {
            if (lastCustom) load(lastCustom, model.trace(lastCustom.givens), 2);
            else {
                get("workspace").hidden = true;
                get("proof").hidden = true;
                get("network").hidden = true;
                get("sources").replaceChildren();
            }
            get("board-input").focus();
        } else {
            const entry = cases.get(target.value);
            load(entry, model.archive(entry), 2);
        }
    });
    get("custom").addEventListener("submit", event => {
        event.preventDefault();
        write("input-error", "");
        const textarea = get("board-input");
        textarea.removeAttribute("aria-invalid");
        try {
            const givens = model.normalize(textarea.value);
            const trace = model.trace(givens);
            lastCustom = {givens};
            load(lastCustom, trace, 2);
            get("stages").children[2].focus();
        } catch (error) {
            textarea.setAttribute("aria-invalid", "true");
            write("input-error", error.message);
            get("workspace").hidden = true;
        }
    });
    const first = cases.get(get("case-select").value) ?? SUDOKU_CASES[0];
    get("case-select").value = first.id;
    load(first, model.archive(first), 2);
})();
