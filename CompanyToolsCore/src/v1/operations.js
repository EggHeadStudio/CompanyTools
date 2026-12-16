/** Whitelisted diagnostics; arbitrary messages/stacks/credentials are never returned. */
export function publicError(error, allowedCodes = []) {
  const names = ['Error','TypeError','AbortError','QuotaExceededError','SecurityError','InvalidStateError','VersionError','NotSupportedError'];
  return {name:names.includes(error?.name) ? error.name : 'Error',code:allowedCodes.includes(error?.code) ? error.code : 'operation-failed'};
}
/** Independent, observable operation state. Success requires fulfilled task, never an attempted write. */
export function startOperation(task, {cancelCode = 'operation-cancelled'} = {}) {
  if (typeof task !== 'function') throw new TypeError('Missing operation');
  const controller = new AbortController(); let state = 'running', rejectOperation;
  const promise = new Promise((resolve,reject) => {
    rejectOperation = reject;
    Promise.resolve().then(() => { if (!controller.signal.aborted) return task(controller.signal); }).then(value => {
      if (state === 'running') { state = 'succeeded'; resolve(value); }
    }, error => { if (state === 'running') { state = 'failed'; reject(error); } });
  });
  return Object.freeze({promise,get state(){return state;},cancel(){if (state !== 'running') return; state = 'cancelled';controller.abort();rejectOperation(Object.assign(new Error('Operation cancelled'),{code:cancelCode}));}});
}
