import { next } from '@vercel/functions';
import { valid, headers } from './auth.mjs';
export const config={matcher:'/:path*',runtime:'nodejs'};
export default async function middleware(request){const path=new URL(request.url).pathname;if(path==='/login'||await valid(request.headers.get('cookie'),process.env))return next();return new Response('',{status:303,headers:{...headers,Location:'/login'}})}
