import run_github_backup as b
try:
 b.resume_verification()
except Exception as exc:
 b.status('failed_verification',error=type(exc).__name__+': '+str(exc),complete=False)
 print('VERIFICATION_FAILED',type(exc).__name__,str(exc),flush=True)
 raise SystemExit(1)
