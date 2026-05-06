import React, { useMemo, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { Bot, Building2, FileUp, KeyRound, LogIn, MessageSquare, Search, Send, Users, Wallet } from 'lucide-react';
import './styles.css';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';
const signupSuffix = Math.floor(Date.now() / 1000);

function App() {
  const [token, setToken] = useState(localStorage.getItem('access_token') || '');
  const [tenantId, setTenantId] = useState(localStorage.getItem('tenant_id') || '');
  const [sectionStatus, setSectionStatus] = useState({});
  const [signup, setSignup] = useState({ workspace_name: `Demo Workspace ${signupSuffix}`, name: 'Admin User', email: `admin-${signupSuffix}@example.com`, password: 'password123' });
  const [login, setLogin] = useState({ email: 'admin@example.com', password: 'password123' });
  const [documents, setDocuments] = useState([]);
  const [webUrl, setWebUrl] = useState('https://example.com');
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [chatQuery, setChatQuery] = useState('');
  const [chatMessages, setChatMessages] = useState([]);
  const [conversations, setConversations] = useState([]);
  const [usage, setUsage] = useState(null);
  const [invite, setInvite] = useState({ email: 'teammate@example.com', role: 'member' });
  const [apiKey, setApiKey] = useState({ provider: 'openai', value: '' });

  const headers = useMemo(() => {
    const value = { 'Content-Type': 'application/json' };
    if (token) value.Authorization = `Bearer ${token}`;
    if (tenantId) value['X-Tenant-ID'] = tenantId;
    return value;
  }, [token, tenantId]);

  async function api(path, options = {}) {
    if (options.statusKey) {
      setSectionStatus((items) => ({ ...items, [options.statusKey]: { type: 'loading', message: options.loadingMessage || 'Loading...' } }));
    }
    const requestHeaders = { ...headers, ...(options.headers || {}) };
    if (options.skipTenant) delete requestHeaders['X-Tenant-ID'];
    const response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: options.body instanceof FormData ? { Authorization: token ? `Bearer ${token}` : undefined } : requestHeaders,
    });
    const text = await response.text();
    let data = text;
    try {
      data = text ? JSON.parse(text) : null;
    } catch (_) {}
    if (!response.ok) {
      const message = data?.detail || 'Request failed';
      if (options.statusKey) {
        setSectionStatus((items) => ({ ...items, [options.statusKey]: { type: 'error', message } }));
      }
      throw new Error(message);
    }
    if (options.statusKey) {
      setSectionStatus((items) => ({ ...items, [options.statusKey]: { type: 'success', message: options.successMessage || 'Success' } }));
    }
    return data;
  }

  function saveAuth(data) {
    setToken(data.access_token);
    localStorage.setItem('access_token', data.access_token);
    const payload = JSON.parse(atob(data.access_token.split('.')[1]));
    setTenantId(payload.tenant_id);
    localStorage.setItem('tenant_id', payload.tenant_id);
  }

  async function workspaceSignup(event) {
    event.preventDefault();
    try {
      const data = await api('/auth/workspace-signup', {
        method: 'POST',
        body: JSON.stringify(signup),
        skipTenant: true,
        statusKey: 'signup',
        loadingMessage: 'Creating workspace...',
        successMessage: 'Workspace created. You are signed in.',
      });
      saveAuth(data);
    } catch (_) {}
  }

  async function loginUser(event) {
    event.preventDefault();
    try {
      const data = await api('/auth/login', {
        method: 'POST',
        body: JSON.stringify(login),
        statusKey: 'login',
        loadingMessage: 'Signing in...',
        successMessage: 'Login successful.',
      });
      saveAuth(data);
    } catch (_) {}
  }

  async function uploadDocument(event) {
    event.preventDefault();
    const file = event.target.file.files[0];
    if (!file) return;
    const form = new FormData();
    form.append('file', file);
    try {
      await api('/documents/upload', {
        method: 'POST',
        body: form,
        statusKey: 'knowledge',
        loadingMessage: 'Uploading and indexing document...',
        successMessage: 'Document uploaded and indexed.',
      });
      await loadDocuments('Documents refreshed.');
    } catch (_) {}
  }

  async function uploadUrl(event) {
    event.preventDefault();
    try {
      await api('/documents/url', {
        method: 'POST',
        body: JSON.stringify({ url: webUrl }),
        statusKey: 'knowledge',
        loadingMessage: 'Ingesting URL...',
        successMessage: 'URL ingested and indexed.',
      });
      await loadDocuments('Documents refreshed.');
    } catch (_) {}
  }

  async function loadDocuments(successMessage = 'Documents loaded.') {
    try {
      setDocuments(await api('/documents/', {
        statusKey: 'knowledge',
        loadingMessage: 'Loading documents...',
        successMessage,
      }));
    } catch (_) {}
  }

  async function runSearch(event) {
    event.preventDefault();
    try {
      const results = await api('/search/', {
        method: 'POST',
        body: JSON.stringify({ query: searchQuery, limit: 5 }),
        statusKey: 'search',
        loadingMessage: 'Searching workspace knowledge...',
        successMessage: 'Search complete.',
      });
      setSearchResults(results);
    } catch (_) {}
  }

  async function sendChat(event) {
    event.preventDefault();
    const question = chatQuery;
    setChatQuery('');
    setChatMessages((items) => [...items, { role: 'user', content: question }]);
    try {
      const data = await api('/chat/', {
        method: 'POST',
        body: JSON.stringify({ query: question }),
        statusKey: 'chat',
        loadingMessage: 'Thinking...',
        successMessage: 'Response ready.',
      });
      setChatMessages((items) => [...items, { role: 'assistant', content: data.answer, sources: data.sources }]);
      await loadConversations('Conversations updated.');
    } catch (_) {}
  }

  async function loadConversations(successMessage = 'Conversations loaded.') {
    try {
      setConversations(await api('/chat/conversations', {
        statusKey: 'conversations',
        loadingMessage: 'Loading conversations...',
        successMessage,
      }));
    } catch (_) {}
  }

  async function loadUsage() {
    try {
      setUsage(await api('/usage/summary', {
        statusKey: 'usage',
        loadingMessage: 'Loading usage...',
        successMessage: 'Usage loaded.',
      }));
    } catch (_) {}
  }

  async function createInvite(event) {
    event.preventDefault();
    try {
      await api('/invites/', {
        method: 'POST',
        body: JSON.stringify(invite),
        statusKey: 'invite',
        loadingMessage: 'Creating invite...',
        successMessage: 'Invite created.',
      });
    } catch (_) {}
  }

  async function saveApiKey(event) {
    event.preventDefault();
    try {
      await api('/api-keys/', {
        method: 'POST',
        body: JSON.stringify(apiKey),
        statusKey: 'apiKey',
        loadingMessage: 'Saving API key...',
        successMessage: 'API key saved.',
      });
      setApiKey({ ...apiKey, value: '' });
    } catch (_) {}
  }

  function logout() {
    setToken('');
    setTenantId('');
    localStorage.clear();
  }

  return (
    <main>
      <header className="hero">
        <div>
          <p className="eyebrow">Private Company Knowledge Assistant</p>
          <h1>RAG SaaS MVP Console</h1>
          <p>Signup, upload docs, search, chat with sources, invite users, and watch usage from one simple frontend.</p>
        </div>
        <div className="status">
          <span>{token ? 'Signed in' : 'Not signed in'}</span>
          {token && <button onClick={logout}>Logout</button>}
        </div>
      </header>

      <section className="grid two">
        <Card icon={<Building2 />} title="Workspace Signup">
          <form onSubmit={workspaceSignup}>
            <Input label="Workspace" value={signup.workspace_name} onChange={(v) => setSignup({ ...signup, workspace_name: v })} />
            <Input label="Name" value={signup.name} onChange={(v) => setSignup({ ...signup, name: v })} />
            <Input label="Email" value={signup.email} onChange={(v) => setSignup({ ...signup, email: v })} />
            <Input label="Password" type="password" value={signup.password} onChange={(v) => setSignup({ ...signup, password: v })} />
            <button>Create workspace</button>
          </form>
          <StatusLine status={sectionStatus.signup} />
        </Card>

        <Card icon={<LogIn />} title="Login">
          <form onSubmit={loginUser}>
            <Input label="Tenant ID" value={tenantId} onChange={setTenantId} />
            <Input label="Email" value={login.email} onChange={(v) => setLogin({ ...login, email: v })} />
            <Input label="Password" type="password" value={login.password} onChange={(v) => setLogin({ ...login, password: v })} />
            <button>Login</button>
          </form>
          <StatusLine status={sectionStatus.login} />
        </Card>
      </section>

      <section className="grid two">
        <Card icon={<FileUp />} title="Knowledge Upload">
          <form onSubmit={uploadDocument}>
            <input name="file" type="file" accept=".pdf,.docx,.txt,.md,.markdown,.csv,.json,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain,text/markdown,text/csv,application/json" />
            <button disabled={!token}>Upload file</button>
          </form>
          <p className="muted">Supported: PDF, DOCX, TXT, Markdown, CSV, JSON, and web URLs.</p>
          <form className="urlForm" onSubmit={uploadUrl}>
            <input value={webUrl} onChange={(event) => setWebUrl(event.target.value)} placeholder="https://example.com/docs" />
            <button disabled={!token}>Ingest URL</button>
          </form>
          <button className="secondary" onClick={loadDocuments} disabled={!token}>Refresh documents</button>
          <StatusLine status={sectionStatus.knowledge} />
          <List items={documents.map((doc) => `${doc.filename} - ${doc.status} - ${doc.chunk_count} chunks`)} />
        </Card>

        <Card icon={<Search />} title="Search Knowledge">
          <form onSubmit={runSearch}>
            <textarea value={searchQuery} onChange={(e) => setSearchQuery(e.target.value)} placeholder="Search company knowledge..." />
            <button disabled={!token}>Search</button>
          </form>
          <StatusLine status={sectionStatus.search} />
          <div className="results">
            {searchResults.map((item) => <Source key={`${item.document_id}-${item.chunk_id}`} source={item} />)}
          </div>
        </Card>
      </section>

      <section className="grid chatGrid">
        <Card icon={<MessageSquare />} title="Chat">
          <div className="chatBox">
            {chatMessages.map((message, index) => (
              <div className={`bubble ${message.role}`} key={index}>
                <strong>{message.role}</strong>
                <p>{message.content}</p>
                {message.sources?.length > 0 && <List items={message.sources.map((source) => `${source.label} (${source.score})`)} />}
              </div>
            ))}
          </div>
          <form className="send" onSubmit={sendChat}>
            <input value={chatQuery} onChange={(e) => setChatQuery(e.target.value)} placeholder="Ask a question..." />
            <button disabled={!token}><Send size={16} /> Send</button>
          </form>
          <StatusLine status={sectionStatus.chat} />
        </Card>

        <Card icon={<Bot />} title="Conversations">
          <button className="secondary" onClick={loadConversations} disabled={!token}>Refresh</button>
          <StatusLine status={sectionStatus.conversations} />
          <List items={conversations.map((item) => item.title)} />
        </Card>
      </section>

      <section className="grid three">
        <Card icon={<Users />} title="Invite User">
          <form onSubmit={createInvite}>
            <Input label="Email" value={invite.email} onChange={(v) => setInvite({ ...invite, email: v })} />
            <Input label="Role" value={invite.role} onChange={(v) => setInvite({ ...invite, role: v })} />
            <button disabled={!token}>Create invite</button>
          </form>
          <StatusLine status={sectionStatus.invite} />
        </Card>

        <Card icon={<Wallet />} title="Usage">
          <button className="secondary" onClick={loadUsage} disabled={!token}>Load usage</button>
          <StatusLine status={sectionStatus.usage} />
          {usage && <pre>{JSON.stringify(usage, null, 2)}</pre>}
        </Card>

        <Card icon={<KeyRound />} title="API Key Vault">
          <form onSubmit={saveApiKey}>
            <Input label="Provider" value={apiKey.provider} onChange={(v) => setApiKey({ ...apiKey, provider: v })} />
            <Input label="Key" type="password" value={apiKey.value} onChange={(v) => setApiKey({ ...apiKey, value: v })} />
            <button disabled={!token}>Save key</button>
          </form>
          <StatusLine status={sectionStatus.apiKey} />
        </Card>
      </section>
    </main>
  );
}

function Card({ icon, title, children }) {
  return <article className="card"><h2>{icon}{title}</h2>{children}</article>;
}

function Input({ label, value, onChange, type = 'text' }) {
  return <label><span>{label}</span><input type={type} value={value} onChange={(e) => onChange(e.target.value)} /></label>;
}

function StatusLine({ status }) {
  if (!status) return null;
  return <p className={`sectionStatus ${status.type}`}>{status.message}</p>;
}

function List({ items }) {
  if (!items.length) return <p className="muted">No items yet.</p>;
  return <ul>{items.map((item, index) => <li key={index}>{item}</li>)}</ul>;
}

function Source({ source }) {
  return <div className="source"><strong>{source.filename} {source.page_number !== null ? `p.${source.page_number}` : ''}</strong><p>{source.text}</p><small>Score: {source.score}</small></div>;
}

createRoot(document.getElementById('root')).render(<App />);
