import { readFile } from 'node:fs/promises';
import { handle } from '../auth.mjs';
export default {fetch(request){return handle(request,process.env,()=>readFile(new URL('../private/course.html',import.meta.url),'utf8'))}};
