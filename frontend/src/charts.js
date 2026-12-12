import {badge, element, dataTable} from './components.js';

export function bars(title, axis, series, rows, max) {
    const section = element('section', undefined, 'card chart-card');
    const head = element('div', undefined, 'section-heading');
    const legend = element('div', undefined, 'legend');
    series.forEach((name, index) => legend.append(badge(name, 'series-' + index)));
    head.append(element('h3', title), legend);
    section.append(head, element('p', axis, 'muted chart-unit'));
    for (const [label, ...values] of rows) {
        const row = element('div', undefined, 'bar-group analytics-bars');
        const stack = element('div', undefined, 'bar-stack');
        values.forEach((value, index) => {
            const line = element('div', undefined, 'bar-line');
            const meter = element('meter', undefined, 'bar series-' + index);
            meter.max = max;
            meter.value = value;
            meter.setAttribute('aria-label', label + ' · ' + series[index] + ' · ' + axis);
            line.append(meter, element('span', value, 'bar-value'));
            stack.append(line);
        });
        row.append(element('strong', label), stack);
        section.append(row);
    }
    return section;
}

const SVG_NS = 'http://www.w3.org/2000/svg';

function svgElement(name, attrs, value) {
    const node = document.createElementNS(SVG_NS, name);
    for (const [key, attr] of Object.entries(attrs)) node.setAttribute(key, attr);
    if (value !== undefined) node.textContent = value;
    return node;
}

export function trend(title, unit, xLabel, points, max, format) {
    const figure = element('figure', undefined, 'card chart-card trend');
    const svg = svgElement('svg', {viewBox: '0 0 540 220', 'aria-hidden': 'true'});
    const plot = {left: 80, right: 515, top: 19, bottom: 169};
    const x = index => plot.left + 20 + index / Math.max(1, points.length - 1) * (plot.right - plot.left - 40);
    const y = value => plot.bottom - value / max * (plot.bottom - plot.top);
    for (const tick of [0, max / 2, max]) {
        svg.append(svgElement('line', {x1: plot.left, x2: plot.right, y1: y(tick), y2: y(tick), class: 'grid-line'}),
            svgElement('text', {x: plot.left - 8, y: y(tick) + 4, 'text-anchor': 'end'}, format(tick)));
    }
    svg.append(svgElement('polyline', {
        points: points.map(([, value], i) => x(i) + ',' + y(value)).join(' '), class: 'trend-line',
    }));
    points.forEach(([label, value], i) => {
        const dot = svgElement('circle', {cx: x(i), cy: y(value), r: 4, class: 'trend-point'});
        dot.append(svgElement('title', {}, label + ': ' + format(value)));
        svg.append(dot, svgElement('text', {x: x(i), y: 191, 'text-anchor': 'middle'}, label));
    });
    svg.append(svgElement('text', {x: 300, y: 214, 'text-anchor': 'middle'}, xLabel));
    figure.append(element('h3', title), element('p', unit, 'muted chart-unit'), svg,
        dataTable(title, [xLabel, unit], points.map(([label, value]) => [label, format(value)])));
    return figure;
}

export function heatmap(title, labels, predictions, matrix) {
    const section = element('section', undefined, 'card chart-card');
    const total = matrix.flat().reduce((sum, value) => sum + value, 0);
    const max = Math.max(1, ...matrix.flat());
    const grid = dataTable(title, ['Actual ↓ / Predicted →', ...predictions],
        matrix.map((values, index) => [labels[index], ...values]));
    grid.classList.add('matrix-scroll');
    grid.querySelectorAll('tbody tr').forEach((row, i) => {
        row.querySelectorAll('td').forEach((cell, j) => {
            const value = matrix[i][j];
            cell.classList.add('heat-' + (value === 0 ? 0 : Math.ceil(value / max * 4)));
        });
    });
    section.append(element('h3', title), element('p', 'Cell counts · n = ' + total +
        ' · Darker cells indicate higher counts', 'muted chart-unit'), grid);
    return section;
}

export function budgetBar(title, ceiling, segments, format) {
    const figure = element('figure', undefined, 'budget-visual');
    const bar = svgElement('svg', {viewBox: '0 0 ' + ceiling + ' 18', preserveAspectRatio: 'none', 'aria-hidden': 'true'});
    let cursor = 0;
    for (const [index, [, amount]] of segments.entries()) {
        bar.append(svgElement('rect', {x: cursor, width: amount, y: 0, height: 18, class: 'budget-segment-' + index}));
        cursor += amount;
    }
    const legend = element('ul', undefined, 'budget-legend');
    segments.forEach(([label, amount], index) => {
        legend.append(element('li', label + ' · ' + format(amount), 'budget-key-' + index));
    });
    figure.append(element('figcaption', title), bar, legend);
    return figure;
}
