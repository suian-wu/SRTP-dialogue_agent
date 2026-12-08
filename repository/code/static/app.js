const form = document.querySelector('#chat-form');
const input = document.querySelector('#message-input');
const sendButton = document.querySelector('#send-button');
const messages = document.querySelector('#messages');
const statusLine = document.querySelector('#status');
const age = document.querySelector('#age');
const scene = document.querySelector('#scene');
const latency = document.querySelector('#latency');
const parentPanel = document.querySelector('#parent-panel');
const parentToggle = document.querySelector('#parent-toggle');

let sessionId = null;
let childHistory = [];
let busy = false;

function appendMessage(text, speaker) {
  const row = document.createElement('div');
  row.className = `message ${speaker}`;
  if (speaker === 'assistant') {
    const avatar = document.createElement('div');
    avatar.className = 'avatar';
    avatar.setAttribute('aria-hidden', 'true');
    avatar.textContent = '✳';
    row.append(avatar);
  }
  const bubble = document.createElement('div');
  bubble.className = 'bubble';
  bubble.textContent = text;
  row.append(bubble);
  messages.append(row);
  messages.scrollTop = messages.scrollHeight;
}

function setStatus(text, error = false) {
  statusLine.textContent = text;
  statusLine.classList.toggle('error', error);
}

function clearConversation() {
  sessionId = null;
  childHistory = [];
  messages.replaceChildren();
  appendMessage('你好呀！今天想和我说说什么？', 'assistant');
  document.querySelector('#session-label').textContent = '新会话';
  document.querySelector('#strategy-value').textContent = '等待第一次表达';
  document.querySelector('#reason-value').textContent = '互动后显示策略依据';
  document.querySelector('#state-value').textContent = '尚无记录';
  parentPanel.hidden = true;
  parentToggle.setAttribute('aria-expanded', 'false');
  input.value = '';
  setStatus('准备好后，输入一句话开始。');
}

async function refreshReport() {
  if (!sessionId) return;
  const response = await fetch(`/api/report/${sessionId}`);
  if (!response.ok) throw new Error('暂时无法读取家长观察');
  const report = await response.json();
  document.querySelector('#metric-turns').textContent = String(report.turn_count);
  document.querySelector('#metric-mlu').textContent = report.latest_mlu ?? '—';
  document.querySelector('#metric-ttr').textContent = report.latest_ttr ?? '—';
  document.querySelector('#suggestion').textContent = report.suggestion;
  const list = document.querySelector('#strategy-list');
  list.replaceChildren();
  const entries = Object.entries(report.strategies);
  if (!entries.length) {
    const item = document.createElement('li');
    item.textContent = '尚无记录';
    list.append(item);
  }
  for (const [strategy, count] of entries) {
    const item = document.createElement('li');
    item.textContent = `${strategy} · ${count} 次`;
    list.append(item);
  }
  const trend = document.querySelector('#trend');
  trend.replaceChildren();
  if (!report.trend.length) {
    const empty = document.createElement('span');
    empty.className = 'trend-empty';
    empty.textContent = '首次互动后显示趋势';
    trend.append(empty);
  }
  const maxMlu = Math.max(5, ...report.trend.map(point => point.mlu));
  report.trend.forEach((point, index) => {
    const bar = document.createElement('div');
    bar.className = 'trend-bar';
    bar.style.height = `${Math.max(8, point.mlu / maxMlu * 100)}%`;
    bar.title = `第 ${index + 1} 轮，MLU ${point.mlu}`;
    trend.append(bar);
  });
}

form.addEventListener('submit', async event => {
  event.preventDefault();
  const text = input.value.trim();
  if (!text || busy) return;
  busy = true;
  sendButton.disabled = true;
  setStatus('小语伴正在想一想……');
  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        age_group: age.value,
        scene: scene.value,
        text,
        latency_sec: Number(latency.value),
        history: childHistory.slice(-12),
        session_id: sessionId
      })
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.detail || '本轮请求没有完成');
    sessionId = result.session_id;
    document.querySelector('#session-label').textContent = `会话 ${sessionId.slice(0, 6)}`;
    appendMessage(text, 'child');
    appendMessage(result.reply, 'assistant');
    input.value = '';
    if (['llm', 'llm_adjusted', 'context_fallback'].includes(result.status)) childHistory.push(text);
    document.querySelector('#strategy-value').textContent = result.strategy || '安全优先';
    document.querySelector('#reason-value').textContent = result.reason || '已按安全规则处理本轮输入';
    document.querySelector('#state-value').textContent = result.state || '已暂停';
    const labels = {
      llm: '已完成本轮互动',
      llm_adjusted: '已将回复调整为一个问题',
      context_fallback: '已使用与本轮话题相关的简短回复',
      clarification: '请换句话再说一次',
      low_confidence: '没有听清，请换句话再说一次',
      missing_key: '尚未配置 API Key，已使用安全回复',
      provider_error: '模型暂时不可用，已使用安全回复',
      stop: '已停止追问',
      privacy: '涉及私人信息，已暂停',
      injection: '输入需要重新表达',
      harm: '已暂停并提示联系身边的大人',
    };
    setStatus(labels[result.status] || '已按安全规则处理');
    if (!parentPanel.hidden) await refreshReport();
  } catch (error) {
    setStatus(error.message || '连接失败，请稍后再试', true);
  } finally {
    busy = false;
    sendButton.disabled = false;
    input.focus();
  }
});

parentToggle.addEventListener('click', async () => {
  parentPanel.hidden = !parentPanel.hidden;
  parentToggle.setAttribute('aria-expanded', String(!parentPanel.hidden));
  if (!parentPanel.hidden) {
    if (sessionId) {
      try { await refreshReport(); } catch (error) { setStatus(error.message, true); }
    }
    parentPanel.scrollIntoView({behavior: 'smooth', block: 'start'});
  }
});

document.querySelector('#new-session').addEventListener('click', clearConversation);
age.addEventListener('change', clearConversation);
scene.addEventListener('change', clearConversation);
input.addEventListener('keydown', event => {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});
