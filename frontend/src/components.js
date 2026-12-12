const paths = {
    shield: 'M12 22s7-3 7-10V6l-7-3-7 3v6c0 7 7 10 7 10Z M9 12l2 2 4-4',
    overview: 'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
    chat: 'M20 15a2 2 0 0 1-2 2H8l-4 4V5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2Z M8 8h8 M8 12h5',
    search: 'M20 20l-4-4 M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14Z',
    users: 'M15 20v-2a4 4 0 0 0-4-4H7a4 4 0 0 0-4 4v2 M13 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0Z M21 20v-2a4 4 0 0 0-3-4 M16 3a4 4 0 0 1 0 8',
    policy: 'M12 3v18 M8 21h8 M4 7h16 M6 7l-3 6h6l-3-6Z M18 7l-3 6h6l-3-6Z',
    audit: 'M7 4H5v17h14V4h-2 M8 2h8v4H8z M8 11h8 M8 15h8',
    chart: 'M4 3v17h17 M8 16v-4 M13 16V8 M18 16V5',
    activity: 'M3 12h4l3-7 4 14 3-7h4',
    archive: 'M4 4h16v5H4z M6 9v11h12V9 M10 13h4',
    menu: 'M4 6h16 M4 12h16 M4 18h16',
    refresh: 'M20 7v5h-5 M20 12a8 8 0 1 0-2 5',
    check: 'M20 6 9 17l-5-5',
    alert: 'M12 8v4 M12 16h.01 M12 3l10 18H2z',
    arrow: 'M4 12h15 M13 6l6 6-6 6',
};

export function element(tag, text, className) {
    const result = document.createElement(tag);
    if (text !== undefined) result.textContent = text;
    if (className) result.className = className;
    return result;
}

export function icon(name) {
    const ns = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(ns, 'svg');
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('fill', 'none');
    svg.setAttribute('stroke', 'currentColor');
    svg.setAttribute('stroke-width', '1.65');
    svg.setAttribute('stroke-linecap', 'round');
    svg.setAttribute('stroke-linejoin', 'round');
    svg.setAttribute('aria-hidden', 'true');
    const path = document.createElementNS(ns, 'path');
    path.setAttribute('d', paths[name]);
    svg.append(path);
    return svg;
}

export function badge(text, tone) {
    return element('span', text, 'badge ' + tone);
}

export function metric(label, value, caption, symbol) {
    const card = element('article', undefined, 'card metric');
    const heading = element('div', undefined, 'metric-heading');
    heading.append(element('h3', label));
    const mark = element('span', undefined, 'metric-icon');
    mark.append(icon(symbol));
    heading.append(mark);
    card.append(heading, element('p', value, 'metric-value'), element('p', caption, 'muted'));
    return card;
}

export function stateBox(title, message, tone = 'neutral') {
    const box = element('div', undefined, 'state-box state-' + tone);
    box.append(element('strong', title), element('p', message));
    return box;
}

export function dataTable(caption, headers, rows) {
    const scroll = element('div', undefined, 'table-scroll');
    scroll.tabIndex = 0;
    scroll.setAttribute('role', 'region');
    scroll.setAttribute('aria-label', caption);
    const table = element('table');
    const cap = element('caption', caption, 'sr-only');
    const head = element('thead');
    const header = element('tr');
    for (const label of headers) {
        const cell = element('th', label);
        cell.scope = 'col';
        header.append(cell);
    }
    head.append(header);
    const body = element('tbody');
    for (const values of rows) {
        const row = element('tr');
        values.forEach((value, index) => {
            const cell = element(index === 0 ? 'th' : 'td', value);
            if (index === 0) cell.scope = 'row';
            row.append(cell);
        });
        body.append(row);
    }
    table.append(cap, head, body);
    scroll.append(table);
    return scroll;
}
