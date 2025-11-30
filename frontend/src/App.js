import React, {useEffect, useState} from 'react';
import { fetchProducts, register, login, addToCart, getCart, createOrder } from './api';

function App(){
  const [view, setView] = useState('products');
  const [products, setProducts] = useState([]);
  const [selected, setSelected] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token') || '');
  const [cart, setCart] = useState([]);

  useEffect(()=>{ fetchProducts().then(setProducts).catch(console.error); }, []);

  useEffect(()=>{ if(token){ getCart(token).then(d=>setCart(d)).catch(()=>setCart([])); } }, [token]);

  async function handleRegister(e){
    e.preventDefault();
    const name = e.target.name.value; const email = e.target.email.value; const password = e.target.password.value;
    try{ const res = await register(name,email,password); localStorage.setItem('token', res.token); setToken(res.token); setView('products'); }catch(err){ alert('Register error'); }
  }

  async function handleLogin(e){
    e.preventDefault();
    const email = e.target.email.value; const password = e.target.password.value;
    try{ const res = await login(email,password); localStorage.setItem('token', res.token); setToken(res.token); setView('products'); }catch(err){ alert('Login error'); }
  }

  async function handleAddToCart(productId){
    if(!token){ alert('Please login'); return; }
    try{ await addToCart(token, productId, 1); alert('Added'); const c = await getCart(token); setCart(c); }catch(err){ alert('Error adding'); }
  }

  async function handleCheckout(){
    if(!token){ alert('Login'); return; }
    const items = cart.map(i=>({product_id: i.product._id, qty: i.qty}));
    const total = cart.reduce((s,i)=> s + i.product.price * i.qty, 0);
    try{ await createOrder(token, items, total); alert('Order placed'); setCart([]); }catch(err){ alert('Checkout error'); }
  }

  return (
    <div className="app">
      <header>
        <h1>Skincare Store</h1>
        <nav>
          <button onClick={()=>setView('products')}>Products</button>
          <button onClick={()=>setView('cart')}>Cart ({cart.length})</button>
          {!token && <button onClick={()=>setView('login')}>Login</button>}
          {!token && <button onClick={()=>setView('register')}>Register</button>}
          {token && <button onClick={()=>{ localStorage.removeItem('token'); setToken(''); setCart([]); }}>Logout</button>}
        </nav>
      </header>

      <main>
        {view==='products' && (
          <div className="grid">
            {products.map(p=>(
              <div className="card" key={p._id}>
                <img src={p.images && p.images[0] ? p.images[0] : 'https://via.placeholder.com/300'} alt={p.title} />
                <h3>{p.title}</h3>
                <p>{p.description}</p>
                <div>₹ {p.price}</div>
                <button onClick={()=>handleAddToCart(p._id)}>Add to cart</button>
              </div>
            ))}
          </div>
        )}

        {view==='cart' && (
          <div>
            <h2>Your Cart</h2>
            {cart.length===0 && <p>Cart empty</p>}
            <ul>
              {cart.map((it, idx)=>(
                <li key={idx}>{it.product.title} x {it.qty} — ₹ {it.product.price * it.qty}</li>
              ))}
            </ul>
            <button onClick={handleCheckout}>Checkout</button>
          </div>
        )}

        {view==='register' && (
          <form onSubmit={handleRegister}>
            <h2>Register</h2>
            <input name="name" placeholder="Name" required />
            <input name="email" type="email" placeholder="Email" required />
            <input name="password" type="password" placeholder="Password" required />
            <button type="submit">Register</button>
          </form>
        )}

        {view==='login' && (
          <form onSubmit={handleLogin}>
            <h2>Login</h2>
            <input name="email" type="email" placeholder="Email" required />
            <input name="password" type="password" placeholder="Password" required />
            <button type="submit">Login</button>
          </form>
        )}
      </main>

      <footer>Simple Skincare e-commerce prototype</footer>
    </div>
  );
}

export default App;
