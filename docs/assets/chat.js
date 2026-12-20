/* AI 聊天：訪客自備 Claude API key，從瀏覽器直接呼叫 API（本站沒有後端）。
   key 只放在 sessionStorage：關掉分頁就消失，不會寫進網址、log 或任何檔案。 */
import { cite, data, el } from './ask.js';

const MODEL = 'claude-opus-5-5';
const KEY = 'paper-memory-key';
const $ = id => document.getElementById(id);

/* 全部筆記都放進 system prompt 並開啟快取：同一段對話的後續問題會便宜很多。 */
const notes = data.papers.map(p => `<paper slug="${p.slug}">
${p.short} (${p.year}) ${p.title}｜${p.authors.join(', ')}｜${p.venue}
一句話：${p.oneliner}
建立在：${p.builds_on.join(', ') || '（筆記裡沒有）'}
${p.claims.map(c => `- [${c.section}] ${c.text} ${c.cites.map(id => `[${p.slug}:${id}]`).join(' ')}`).join('\n')}
原文引文：
${Object.entries(p.quotes).map(([id, q]) => `[${p.slug}:${id}] p.${q.page} "${q.text}"`).join('\n')}
</paper>`).join('\n\n');
const concepts = data.concepts.map(c => `- ${c.name}：${c.definition}（${c.papers.map(x => x.slug).join(', ')}）`).join('\n');

const SYSTEM = `你是「Paper Memory 論文記憶庫」的助教，根據下面的論文筆記回答問題。預設用繁體中文，專有名詞保留英文。

回答方式：
- 先直接回答問題，再補充理由或脈絡。一般問題 300 字以內；問發展史時，依時間順序說明每篇論文解決了前一篇的什麼問題。
- 每個來自筆記的主張後面都標出處，格式是 [slug:段落id]，例如 [rag-2020:p3-c2]。一個方括號只放一個出處，而且只能用筆記裡真的有的 id。
- 筆記沒有寫到的就直說「筆記裡沒有」。要用你自己的知識補充時，另起一段並以「筆記以外：」開頭，這一段不要標出處。
- 需要引用原文時逐字引用，不要改寫後加引號。
- 排版只用段落、「- 」條列和 **粗體**，不要用標題、表格或程式碼區塊。

<notes>
${notes}

概念：
${concepts}
</notes>`;

/* ── key ── */
const keyInput = $('chat-key');
keyInput.value = sessionStorage.getItem(KEY) ?? '';
keyInput.addEventListener('input', () => sessionStorage.setItem(KEY, keyInput.value.trim()));
$('key-clear').addEventListener('click', () => { keyInput.value = ''; sessionStorage.removeItem(KEY); });

/* ── 把回答畫成 DOM（只支援段落、條列、粗體、出處） ── */
function inline(text) {
  return text.split(/(\*\*[^*]+\*\*|\[[a-z0-9-]+:p\d+-c\d+\])/).filter(Boolean).map(part => {
    const ref = part.match(/^\[([a-z0-9-]+):(p\d+-c\d+)\]$/);
    if (ref) return cite(ref[1], ref[2]);
    return part.startsWith('**') && part.length > 4 ? el('b', {}, part.slice(2, -2)) : part;
  });
}
function render(text) {
  const out = [];
  let list = null;
  for (const line of text.split('\n')) {
    const item = line.match(/^\s*(?:[-*•]|\d+\.)\s+(.*)$/);
    if (item) {
      if (!list) out.push(list = el('ul'));
      list.append(el('li', {}, ...inline(item[1])));
    } else if (line.trim()) {
      list = null;
      out.push(el('p', {}, ...inline(line.replace(/^#+\s*/, ''))));
    }
  }
  return out;
}

/* ── 對話 ── */
const history = [];
let stream = null;

function bubble(who, cls) {
  const body = el('div', { class: 'body' });
  $('chat-log').append(el('div', { class: `bubble ${cls}` }, el('span', { class: 'who' }, who), body));
  return body;
}

/** 回傳給 API 的 assistant 內容要原封不動；唯一例外是中途換過模型時，換模型前的 thinking 要拿掉。 */
function forHistory(content) {
  const cut = content.findLastIndex(b => b.type === 'fallback');
  return content.filter((b, i) => i >= cut || b.type === 'text' || b.type === 'fallback');
}

function explain(Anthropic, error) {
  if (error instanceof Anthropic.APIUserAbortError) return '已停止。';
  if (error instanceof Anthropic.AuthenticationError) return 'API key 無效，請檢查後再試一次。';
  if (error instanceof Anthropic.PermissionDeniedError) return '這把 key 沒有使用這個模型的權限。';
  if (error instanceof Anthropic.RateLimitError) return '請求太頻繁或超過額度，請稍後再試。';
  if (error instanceof Anthropic.APIConnectionError) return '連不上 api.anthropic.com，請檢查網路。';
  if (error instanceof Anthropic.APIError) return `API 回傳錯誤（${error.status ?? '未知'}）：${error.message}`;
  return `發生錯誤：${error.message}`;
}

async function send(question) {
  const button = $('chat-send');
  bubble('我', 'me').append(el('p', {}, question));
  const body = bubble('AI 助教', 'ai');
  body.append(el('p', { class: 'wait' }, '思考中…'));
  button.textContent = '停止';
  history.push({ role: 'user', content: question });

  let Anthropic, text = '', frame = 0;
  const draw = () => { frame = 0; body.replaceChildren(...render(text)); };
  try {
    ({ default: Anthropic } = await import('./vendor/anthropic-sdk.js'));
    const client = new Anthropic({ apiKey: keyInput.value.trim(), dangerouslyAllowBrowser: true });
    stream = client.beta.messages.stream({
      model: MODEL,
      max_tokens: 16000,                          // 訪客自己付費，所以設得保守
      output_config: { effort: 'medium' },
      system: [{ type: 'text', text: SYSTEM, cache_control: { type: 'ephemeral' } }],
      cache_control: { type: 'ephemeral' },
      // 安全分類器誤擋時，讓 API 自動換模型重試
      betas: ['server-side-fallback-2026-07-01'],
      fallbacks: 'default',
      messages: history,
    });
    stream.on('text', delta => { text += delta; frame ||= requestAnimationFrame(draw); });
    const message = await stream.finalMessage();
    cancelAnimationFrame(frame);
    draw();
    if (message.stop_reason === 'refusal') {
      history.pop();
      body.append(el('p', { class: 'warn' }, '模型拒絕回答這個問題，請換個問法。'));
      return;
    }
    history.push({ role: 'assistant', content: forHistory(message.content) });
    if (message.stop_reason === 'max_tokens') body.append(el('p', { class: 'warn' }, '回答太長，被截斷了。'));
    const u = message.usage;
    body.append(el('p', { class: 'usage' }, `${message.model}・輸入 ${u.input_tokens + (u.cache_creation_input_tokens ?? 0)}・快取 ${u.cache_read_input_tokens ?? 0}・輸出 ${u.output_tokens} tokens`));
  } catch (error) {
    cancelAnimationFrame(frame);
    history.pop();                                // 這一輪沒完成，不留在對話紀錄裡
    if (text) draw(); else body.replaceChildren();
    body.append(el('p', { class: 'warn' }, Anthropic ? explain(Anthropic, error) : 'AI 元件載入失敗，請檢查網路後再試一次。'));
  } finally {
    stream = null;
    button.textContent = '送出';
  }
}

$('chat-form').addEventListener('submit', e => {
  e.preventDefault();
  if ($('chat-send').textContent === '停止') { stream?.abort(); return; }
  const question = $('chat-input').value.trim();
  if (!question) return;
  if (!keyInput.value.trim()) { keyInput.focus(); return; }
  $('chat-input').value = '';
  send(question);
});
