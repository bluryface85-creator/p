import threading

BUSY_SINGLE_MESSAGE = "⚠️ 𝗔 𝗰𝗮𝗿𝗱 𝗰𝗵𝗲𝗰𝗸 𝗶𝘀 𝗮𝗹𝗿𝗲𝗮𝗱𝘆 𝗶𝗻 𝗽𝗿𝗼𝗴𝗿𝗲𝘀𝘀. 𝗣𝗹𝗲𝗮𝘀𝗲 𝘄𝗮𝗶𝘁 𝗳𝗼𝗿 𝗶𝘁 𝘁𝗼 𝗰𝗼𝗺𝗽𝗹𝗲𝘁𝗲!"
BUSY_MASS_MESSAGE = "⚠️ 𝗔 𝗺𝗮𝘀𝘀 𝗰𝗵𝗲𝗰𝗸 𝗶𝘀 𝗮𝗹𝗿𝗲𝗮𝗱𝘆 𝗿𝘂𝗻𝗻𝗶𝗻𝗴. 𝗦𝘁𝗼𝗽 𝗶𝘁 𝗳𝗶𝗿𝘀𝘁!"
BUSY_MESSAGE = BUSY_MASS_MESSAGE

_LOCK = threading.Lock()
_USER_ACTIVE_JOB = {}
_FIN_LOCK = threading.Lock()
_JOB_POOL = {}
_JOB_FINALIZE = {}


def start_job(uid, gate, job_id):
    with _LOCK:
        if uid in _USER_ACTIVE_JOB:
            return False
        _USER_ACTIVE_JOB[uid] = (gate, job_id)
        return True


def finish_job(uid, gate, job_id):
    with _LOCK:
        if _USER_ACTIVE_JOB.get(uid) == (gate, job_id):
            _USER_ACTIVE_JOB.pop(uid, None)
            return True
        return False


def has_active_job(uid):
    with _LOCK:
        return uid in _USER_ACTIVE_JOB


def register_job(job_id, pool, finalize):
    with _FIN_LOCK:
        _JOB_POOL[job_id] = pool
        _JOB_FINALIZE[job_id] = finalize


def clear_job(job_id):
    with _FIN_LOCK:
        _JOB_POOL.pop(job_id, None)
        _JOB_FINALIZE.pop(job_id, None)


def trigger_stop(job_id):
    with _FIN_LOCK:
        pool = _JOB_POOL.pop(job_id, None)
        fin = _JOB_FINALIZE.pop(job_id, None)
    if pool is not None:
        try:
            pool.shutdown(wait=False, cancel_futures=True)
        except Exception:
            pass
    if fin is not None:
        threading.Thread(target=fin, daemon=True).start()
