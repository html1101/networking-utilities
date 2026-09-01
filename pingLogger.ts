/**
 * To put in CSV format (easy to copy/paste into a Google Sheet)
 * Run with: bun run pingLogger.ts -- csv
 * 
 * To print out the logs directly, don't add CSV argument
 */

import { spawn } from 'node:child_process';
import { appendFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { createInterface } from 'node:readline';

const DURATION_MS = 24 * 60 * 60 * 1000; // 24 hours
const SECS = 60; // ping every 60s

const USE_CSV = process.argv[2] == "csv";
const LOG_FILE = resolve(`google_ping_24hr.${USE_CSV ? "csv" : "log"}`);

async function logToFile(rtt: number) {
  if (USE_CSV) {
    const time = new Date().toLocaleTimeString();
    const offset = (new Date()).getTime() / 1000;
    await appendFile(LOG_FILE, `${time}, ${offset}, ${rtt}\n`);
  } else {
    const timestamp = new Date().toISOString();
    await appendFile(LOG_FILE, `[${timestamp}] RTT: ${rtt}ms\n`);
  }
}

async function runFor24Hours() {
  const startTime = Date.now();
  const endTime = startTime + DURATION_MS;
  if (USE_CSV) {
    await appendFile(LOG_FILE, `time,epoch,ms\n`);
  } else {
    await appendFile(LOG_FILE, 'Starting 24-hour ping test to www.google.com\n');
  }

  const ping = spawn('ping', ['www.google.com', '-i', SECS.toString()]);
  const rl = createInterface({
    input: ping.stdout,
    crlfDelay: Infinity,
  });

  let lastStatusTime = startTime;

  rl.on('line', async (line: string) => {
    const match = line.match(/time=(\d+(?:\.\d+)?) ms/);
    if (match) {
      const rtt = Number(match[1]);
      await logToFile(rtt);
    }

    const now = Date.now();
    if (now - lastStatusTime > 300000) { // Log status every 5 minutes
      const elapsed = Math.floor((now - startTime) / 1000 / 60);
      const remaining = Math.ceil((endTime - now) / 1000 / 60);
      
      // await logToFile(`Status: ${elapsed} minutes elapsed, ${remaining} minutes remaining`);
      lastStatusTime = now;
    }

    if (now >= endTime) {
      ping.kill();
      rl.close();
    }
  });

  ping.stderr.on('data', async (data) => {
    // await logToFile(`Error: ${data.toString().trim()}`);
  });

  await new Promise<void>((resolve) => {
    ping.on('close', () => {
      // logToFile('24-hour ping test completed');
      resolve();
    });
  });
}

runFor24Hours().catch(error => {
  // logToFile(`Fatal error: ${error.message}`);
  process.exit(1);
});
