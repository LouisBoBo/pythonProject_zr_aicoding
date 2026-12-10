import { authFetch } from './http.js'

export async function fetchFaultAlarmStatus() {
  return authFetch('/api/equipment-fault-alarms/status')
}

export async function simulateFaultAlarm(payload) {
  return authFetch('/api/equipment-fault-alarms/simulate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}
