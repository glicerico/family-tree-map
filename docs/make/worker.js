// Corre Python (Pyodide) fuera del hilo principal para que la página no se congele.
// Recibe {id, fn, args} y responde {id, r} con el JSON que devuelve atlas/web.py.
// El árbol de la persona solo vive en la memoria de este worker: no se envía a ningún lado.
// Es un worker de módulo (type: 'module'): importScripts falla con Pyodide 314 en Chrome.
const PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v314.0.8/full/';

const aviso = (etapa, extra) => postMessage({ tipo: 'progreso', etapa, ...extra });

const listo = (async () => {
  aviso('python');
  const { loadPyodide } = await import(PYODIDE + 'pyodide.mjs');
  const py = await loadPyodide({ indexURL: PYODIDE });
  aviso('codigo');
  const zip = await (await fetch('atlas.zip', { cache: 'no-cache' })).arrayBuffer();
  py.unpackArchive(zip, 'zip', { extractDir: '/home/pyodide/ftm' });
  py.runPython("import sys; sys.path.insert(0, '/home/pyodide/ftm')");
  const web = py.pyimport('atlas.web');
  aviso('listo');
  return { py, web };
})();
listo.catch(e => postMessage({ tipo: 'fallo', detalle: String(e && e.message || e) }));

onmessage = async ({ data }) => {
  const { id, fn, args = [] } = data;
  try {
    const { py, web } = await listo;
    let r;
    if (fn === '_archivo') {           // los bytes del archivo que la persona soltó en la página
      py.FS.writeFile('/tmp/entrada', new Uint8Array(args[0]));
      r = '{"ok":true}';
    } else if (fn === '_atlas') {      // la página terminada, como bytes
      const b = py.FS.readFile('/tmp/atlas.html');
      postMessage({ id, r: b }, [b.buffer]);
      return;
    } else {
      r = web[fn](...args);
    }
    postMessage({ id, r });
  } catch (e) {
    postMessage({ id, r: JSON.stringify({ ok: false, error: 'interno', detalle: String(e && e.message || e) }) });
  }
};
