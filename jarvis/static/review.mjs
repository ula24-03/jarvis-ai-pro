import { excerpt } from './excerpt.mjs';

function prepareReview({ source, limit, mode, prefix, status }) {
    if (busy) return;
    const input = document.getElementById(source);
    const text = excerpt(input.value, input.selectionStart, input.selectionEnd, limit);
    if (!text.trim()) {
        document.getElementById(status).textContent = 'Avval matn kiriting yoki kerakli parchani belgilang.';
        return;
    }
    document.getElementById('mode').value = mode;
    const prompt = document.getElementById('prompt');
    prompt.value = prefix + '\n' + text;
    document.querySelector('[data-tab=talk]').click();
    prompt.focus();
}

for (const [button, task] of [
    ['codeAsk', 'Quyidagi kodni tekshir va xatolarini tushuntir'],
    ['codeExplain', 'Quyidagi kodni tushuntir']
]) {
    document.getElementById(button).onclick = () => prepareReview({
        source: 'codeInput', limit: 850, mode: 'code', status: 'codeNote',
        prefix: task + ' (' + document.getElementById('codeLang').value + '):'
    });
}

document.getElementById('docAsk').onclick = () => {
    const question = document.getElementById('docQuestion').value.trim() || 'Asosiy fikrlarni tushuntir';
    prepareReview({
        source: 'docText', limit: 1800, mode: 'document', status: 'docStatus',
        prefix: 'Savol: ' + question + '\nHujjat parchasi:'
    });
};
