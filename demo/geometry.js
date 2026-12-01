"use strict";

(() => {
    const get = id => document.getElementById(id);
    const canvas = get("geometry-canvas");
    const ctx = canvas.getContext("2d");
    const palette = ["#718791", "#4378b3", "#8554a9", "#13805e"];
    const number = new Intl.NumberFormat("et-EE", {maximumFractionDigits: 2});
    const tableStates = new Map(SUDOKU_GEOMETRY.cases.map(item => [item.id, item]));
    let study;
    let index;

    function render() {
        const {width, height} = canvas.getBoundingClientRect();
        if (!width || !height || !study) return;
        const ratio = window.devicePixelRatio || 1;
        canvas.width = Math.round(width * ratio);
        canvas.height = Math.round(height * ratio);
        ctx.scale(ratio, ratio);
        const padding = {left: width < 430 ? 43 : 56, right: 18, top: 24, bottom: 46};
        const points = study.stages[0].outer;
        const xrange = points.map(p => p[0]);
        const yrange = points.map(p => p[1]);
        const xmin = Math.min(...xrange), xmax = Math.max(...xrange);
        const ymin = Math.min(...yrange), ymax = Math.max(...yrange);
        const gx = width - padding.left - padding.right, gy = height - padding.top - padding.bottom;
        const scale = 0.9 * Math.min(gx / (xmax - xmin), gy / (ymax - ymin));
        const cx = padding.left + gx / 2 - scale * (xmin + xmax) / 2;
        const cy = padding.top + gy / 2 + scale * (ymin + ymax) / 2;
        const x = n => cx + n * scale;
        const y = n => cy - n * scale;

        function line(x1, y1, x2, y2, color) {
            ctx.beginPath();
            ctx.moveTo(x1, y1);
            ctx.lineTo(x2, y2);
            ctx.strokeStyle = color;
            ctx.stroke();
        }

        const interval = [0.25, 0.5, 1, 2, 4, 8, 16].find(tick => tick * scale >= 36) ?? 32;
        const right = width - padding.right;
        const bottom = height - padding.bottom;
        ctx.font = "11px ui-monospace, monospace";
        ctx.fillStyle = "#526861";
        for (let tick = Math.ceil((padding.left - cx) / scale / interval); x(tick * interval) <= right; tick++) {
            const value = tick * interval, px = x(value);
            line(px, padding.top, px, bottom, tick ? "#e1e9e0" : "#b9ccc0");
            ctx.textAlign = "center";
            ctx.fillText(number.format(value), px, bottom + 15);
        }
        for (let tick = Math.ceil((cy - bottom) / scale / interval); y(tick * interval) >= padding.top; tick++) {
            const value = tick * interval, py = y(value);
            line(padding.left, py, right, py, tick ? "#e1e9e0" : "#b9ccc0");
            ctx.textAlign = "right";
            ctx.fillText(number.format(value), padding.left - 7, py + 4);
        }
        ctx.fillStyle = "#314b43";
        ctx.textAlign = "center";
        ctx.fillText("Projektsioon 1", padding.left + gx / 2, height - 12);
        ctx.save();
        ctx.translate(12, padding.top + gy / 2);
        ctx.rotate(-Math.PI / 2);
        ctx.fillText("Projektsioon 2", 0, 0);
        ctx.restore();

        function polygon(vertices, color, fill, dashed = false) {
            if (vertices.length < 2) return;
            ctx.beginPath();
            vertices.forEach(([u, v], i) => { if (i) ctx.lineTo(x(u), y(v)); else ctx.moveTo(x(u), y(v)); });
            if (vertices.length > 2) ctx.closePath();
            if (fill) {
                ctx.fillStyle = color + "24";
                ctx.fill();
            }
            ctx.strokeStyle = color;
            ctx.lineWidth = fill ? 2.4 : 1.4;
            ctx.setLineDash(dashed ? [5, 4] : []);
            ctx.stroke();
            ctx.setLineDash([]);
        }

        const stage = study.stages[index];
        if (get("geometry-overlay").checked) {
            study.stages.forEach((item, i) => {
                if (i !== index) polygon(item.inner, palette[i], false);
            });
        }
        const color = palette[index];
        polygon(stage.inner, color, true);
        if (get("geometry-outer").checked && !stage.exact) polygon(stage.outer, color + "a8", false, true);

        function dot(point, radius, color) {
            ctx.beginPath();
            ctx.arc(x(point[0]), y(point[1]), radius, 0, 2 * Math.PI);
            ctx.fillStyle = color;
            ctx.fill();
        }
        if (get("geometry-samples").checked && !stage.exact) {
            stage.samples.forEach(p => dot(p, 2.8, color + "a8"));
        }
        study.solutions.forEach((point, i) => {
            dot(point, 8, "#f7faf4");
            dot(point, 5.5, "#088056");
            ctx.font = "bold 12px system-ui, sans-serif";
            const rightOfPoint = x(point[0]) < right - 28;
            ctx.textAlign = rightOfPoint ? "left" : "right";
            ctx.fillStyle = "#075e40";
            ctx.fillText(`S${study.solutions.length > 1 ? i + 1 : ""}`, x(point[0]) + (rightOfPoint ? 10 : -10), y(point[1]) - 9);
        });
    }

    function chooseStage(i) {
        index = i;
        const stage = study.stages[i];
        get("geometry-stage").value = i;
        get("geometry-stage").setAttribute("aria-valuetext", `${stage.anchors} ankrut`);
        get("geometry-count").value = `${stage.anchors} ankrut`;
        [...get("geometry-steps").children].forEach((button, j) => {
            button.setAttribute("aria-pressed", String(j === i));
        });
        const [inner, outer] = stage.area;
        const description = stage.exact
            ? study.solutions.length === 1 ? "Täpselt üks punkt" : "Täpne lahendite kumer kate"
            : `Pindala ${number.format(inner)}–${number.format(outer)}`;
        get("geometry-result").textContent = `${description} · ${number.format(stage.rows)} võrrandit · ${number.format(stage.pairs)} paarismuutujat`;
        canvas.setAttribute("aria-label", `${stage.anchors} ankrut. ${description}. ${study.solutions.length} Sudoku lahendit.`);
        render();
    }

    function chooseStudy() {
        study = tableStates.get(get("geometry-case").value) || SUDOKU_GEOMETRY.cases[0];
        const labels = study.stages.map((stage, i) => {
            const button = document.createElement("button");
            button.type = "button";
            button.textContent = stage.anchors;
            button.setAttribute("aria-label", `${stage.anchors} ankrut`);
            button.style.setProperty("--round-color", palette[i]);
            button.addEventListener("click", () => chooseStage(i));
            return button;
        });
        get("geometry-steps").replaceChildren(...labels);
        get("geometry-stage").max = study.stages.length - 1;
        get("geometry-proof").href = study.id === "single"
            ? "../certificates/adaptive_certificate.json" : "triangle-proof.zip";
        get("geometry-method").textContent = `${study.axisName}. Teljed ja mõõtkava püsivad kõigis ringides. Vaheetappides on seesmised katted ja ${SUDOKU_GEOMETRY.angles} LP suunast saadud välispiirid numbrilised. Punkt või kolmnurk lõppastmes on tõendatud. Projektsioon võib muutusi varjata.`;
        chooseStage(0);
    }

    get("geometry-case").addEventListener("change", chooseStudy);
    get("geometry-stage").addEventListener("input", e => chooseStage(Number(e.target.value)));
    for (const id of ["geometry-overlay", "geometry-samples", "geometry-outer"]) {
        get(id).addEventListener("change", render);
    }
    new ResizeObserver(render).observe(canvas);
    chooseStudy();
})();
