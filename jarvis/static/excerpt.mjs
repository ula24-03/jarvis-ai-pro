export function excerpt(value, start, end, limit) {
    const source = start === end ? value : value.slice(start, end);
    return Array.from(source).slice(0, limit).join('');
}
