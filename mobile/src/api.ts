import AsyncStorage from '@react-native-async-storage/async-storage';
const BASE_URL = process.env.EXPO_PUBLIC_API_URL || 'http://10.0.2.2:8000/api/v1';
const TOKEN_KEY = 'crc_access_token';
export async function saveToken(token: string) { await AsyncStorage.setItem(TOKEN_KEY, token); }
export async function clearToken() { await AsyncStorage.removeItem(TOKEN_KEY); }
export async function getToken() { return AsyncStorage.getItem(TOKEN_KEY); }
export async function api<T=any>(path: string, options: RequestInit = {}): Promise<T> {
  const token = await getToken();
  const headers: Record<string,string> = {'Content-Type':'application/json', ...(options.headers as Record<string,string> || {})};
  if (token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(`${BASE_URL}${path}`, {...options, headers});
  const raw = await response.text();
  let data: any = {}; try { data = raw ? JSON.parse(raw) : {}; } catch { data = {detail:raw}; }
  if (!response.ok) {
    if (response.status === 401) await clearToken();
    const message = data.detail || data.non_field_errors?.[0] || Object.values(data).flat().join(' ') || 'Request failed';
    throw new Error(String(message));
  }
  return data as T;
}
export type Product = {id:string;name:string;brand:string;sku:string;description:string;pack_size:string;mrp:string;member_price:string;reference_price:string|null;image_url:string;savings_amount:string;category:{name:string}};
export type Order = {id:string;order_number:string;status:string;total:string;created_at:string;items:any[]};
