import React, { useState, useEffect } from 'react'

const API = '/api'

function Auth({ onLogin }){
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')

  async function login(){
    const res = await fetch(API + '/auth/login_json', {
      method: 'POST', headers: {'Content-Type':'application/json'}, body: JSON.stringify({username,password})
    })
    if(res.ok){
      const data = await res.json()
      localStorage.setItem('token', data.access_token)
      onLogin()
    } else {
      alert('Login failed')
    }
  }

  async function register(){
    const res = await fetch(API + '/auth/register', {method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({username,password})})
    if(res.ok){
      alert('Registered — now log in')
    } else {
      alert('Register failed')
    }
  }

  return (
    <div className="auth-form">
      <input className="auth-input" placeholder="Username" value={username} onChange={e=>setUsername(e.target.value)} />
      <input className="auth-input" placeholder="Password" type="password" value={password} onChange={e=>setPassword(e.target.value)} />
      <div className="auth-actions">
        <button className="btn" onClick={login}>Log in</button>
        <button className="btn ghost" onClick={register}>Sign up</button>
      </div>
    </div>
  )
}

function Composer({ onPosted }){
  const [content, setContent] = useState('')
  async function post(){
    const token = localStorage.getItem('token')
    if(!token){ alert('login first'); return }
    const res = await fetch(API + '/posts/', {method:'POST', headers:{'Content-Type':'application/json','Authorization': 'Bearer '+token}, body: JSON.stringify({content})})
    if(res.ok){ setContent(''); onPosted(); } else { alert('Post failed') }
  }
  return (
    <div className="composer">
      <textarea rows={3} value={content} onChange={e=>setContent(e.target.value)} placeholder="What's on your mind? (280 chars)" />
      <div style={{display:'flex', justifyContent:'flex-end', marginTop:10}}>
        <button className="btn" onClick={post}>Post</button>
      </div>
    </div>
  )
}

function Post({p, onLike, onReply}){
  const [replying, setReplying] = useState(false)
  const [replyText, setReplyText] = useState('')
  return (
    <div className="post-card">
      <div className="post-header">
        <div className="post-avatar" />
        <div>
          <span className="post-username">{p.username || 'user'}</span>
          <span className="post-time" style={{marginLeft:8}}>{new Date(p.created_at).toLocaleString()}</span>
        </div>
      </div>
      <div className="post-content">{p.content}</div>
      <div className="post-actions">
        <button className="action-btn like" onClick={()=>onLike(p.id)}>
          &#9829; {p.likes}
        </button>
        <button className="action-btn reply" onClick={()=>setReplying(!replying)}>
          &#8617; {p.replies?.length||0}
        </button>
      </div>
      {replying && (
        <div className="reply-box">
          <textarea rows={2} value={replyText} onChange={e=>setReplyText(e.target.value)} placeholder="Write a reply..." />
          <div style={{display:'flex', justifyContent:'flex-end', marginTop:8}}>
            <button className="btn" style={{padding:'6px 16px', fontSize:13}} onClick={async ()=>{ await onReply(p.id, replyText); setReplyText(''); setReplying(false)}}>Reply</button>
          </div>
        </div>
      )}
      {p.replies && p.replies.map(r=> (
        <div key={r.id} className="reply-item">
          <div className="reply-content">{r.content}</div>
          <div className="reply-time">{new Date(r.created_at).toLocaleString()}</div>
        </div>
      ))}
    </div>
  )
}

export default function App(){
  const [posts, setPosts] = useState([])
  const [user, setUser] = useState(null)
  const [profileUser, setProfileUser] = useState(null)
  const [profileName, setProfileName] = useState('')

  async function load(){
    const res = await fetch(API + '/posts/')
    if(res.ok){ setPosts(await res.json()) }
  }

  useEffect(()=>{ load() }, [])

  async function onLike(id){
    const token = localStorage.getItem('token')
    if(!token){ alert('login first'); return }
    const res = await fetch(API + `/posts/${id}/like`, {method:'POST', headers:{'Authorization':'Bearer '+token}})
    if(res.ok) load(); else alert('Like failed')
  }

  async function onReply(id, text){
    const token = localStorage.getItem('token')
    const res = await fetch(API + `/posts/${id}/reply`, {method:'POST', headers:{'Content-Type':'application/json','Authorization':'Bearer '+token}, body: JSON.stringify({content:text})})
    if(res.ok) load(); else alert('Reply failed')
  }

  async function onPosted(){ load() }

  function logout(){ localStorage.removeItem('token'); setUser(null) }

  return (
    <div>
      <header className="site-header">
        <div className="container" style={{margin:0, maxWidth:'none'}}>
          <div className="title">MicroBlog</div>
        </div>
      </header>
      <div className="container">
        <div className="layout">
          <aside>
            <div className="card profile-card">
              <div className="avatar" />
              <div>
                <div style={{fontWeight:700, fontSize:16}}>Welcome</div>
                <div className="small">Post short updates, no noise.</div>
              </div>
            </div>

            <div className="card" style={{marginTop:16}}>
              <div className="section-label">Account</div>
              {!localStorage.getItem('token')
                ? <Auth onLogin={()=>{setUser(true); load()}} />
                : <>
                    <div className="logged-in-bar">
                      <div className="logged-in-badge">Logged in</div>
                      <button className="btn ghost" onClick={logout}>Logout</button>
                    </div>
                    <hr className="divider" />
                    <Composer onPosted={onPosted} />
                  </>
              }
            </div>

            <div className="card" style={{marginTop:16}}>
              <div className="section-label">View Profile</div>
              <div className="profile-lookup">
                <input placeholder="Username" value={profileName} onChange={e=>setProfileName(e.target.value)} />
                <button className="btn" style={{padding:'10px 18px'}} onClick={async ()=>{
                  if(!profileName) return alert('Enter a username')
                  const res = await fetch(API + `/users/${encodeURIComponent(profileName)}`)
                  if(res.ok){ setProfileUser(await res.json()) } else { alert('User not found') }
                }}>Go</button>
              </div>
            </div>
          </aside>

          <main>
            <div className="card">
              <h2 style={{marginBottom:4, fontSize:20, fontWeight:800}}>Feed</h2>
              <p className="small" style={{marginBottom:16}}>Latest posts from the community</p>
              {posts.length === 0 && (
                <div className="empty-state">
                  <div className="empty-state-icon">&#9998;</div>
                  <div className="empty-state-text">No posts yet — be the first!</div>
                </div>
              )}
              {posts.map(p=> <div key={p.id} className="feed-item"><Post p={p} onLike={onLike} onReply={onReply} /></div>)}
            </div>
          </main>

          <aside>
            {profileUser && (
              <div className="card">
                <h3 style={{fontSize:18, fontWeight:800, marginBottom:4}}>{profileUser.username}</h3>
                <div className="small">{profileUser.bio}</div>
                <hr className="divider" />
                {profileUser.posts.map(p=> (
                  <div key={p.id} className="profile-detail-post">
                    <div style={{fontSize:14}}>{p.content}</div>
                    <div className="small">{new Date(p.created_at).toLocaleString()}</div>
                  </div>
                ))}
              </div>
            )}
            <div className="card" style={{marginTop: profileUser ? 16 : 0}}>
              <div className="section-label">About</div>
              <div className="small" style={{lineHeight:1.6}}>
                A minimal microblog. Global feed, likes, replies. Nothing more.
              </div>
            </div>
          </aside>
        </div>
      </div>
    </div>
  )
}
