import axios from 'axios';
const API_BASE = 'http://localhost:8000/api';

export async function fetchProducts(){ return axios.get(API_BASE + '/products/').then(r=>r.data); }
export async function register(name,email,password){ return axios.post(API_BASE + '/auth/register/', {name,email,password}).then(r=>r.data); }
export async function login(email,password){ return axios.post(API_BASE + '/auth/login/', {email,password}).then(r=>r.data); }
export async function addToCart(token, productId, qty=1){ return axios.post(API_BASE + '/cart/add/', {product_id: productId, qty}, {headers:{'Authorization':'Bearer ' + token}}).then(r=>r.data); }
export async function getCart(token){ return axios.get(API_BASE + '/cart/', {headers:{'Authorization':'Bearer ' + token}}).then(r=>r.data); }
export async function createOrder(token, items, total){ return axios.post(API_BASE + '/orders/create/', {items, total}, {headers:{'Authorization':'Bearer ' + token}}).then(r=>r.data); }
