import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { resolve4 } from 'node:dns/promises';

const execFileAsync = promisify(execFile);

const JUST_DATA = process.argv[2] == "data";

function getHostname(urlOrHost: string): string {
  try {
    if (urlOrHost.includes('://')) {
      return new URL(urlOrHost).hostname.replace("www.", "");
    }
    return new URL(`https://${urlOrHost}`).hostname.replace("www.", "");
  } catch {
    return urlOrHost.replace(/^https?:\/\//, '').split('/')[0].replace("www.", "");
  }
}

async function pingHost(target: string, count = 5) {
  try {
    const { stdout } = await execFileAsync('ping', ['-c', String(count), target], {
      timeout: 20000,
      maxBuffer: 1024 * 1024,
    });

    const rtts = Array.from(stdout.matchAll(/time=(\d+(?:\.\d+)?) ms/g)).map((m) => Number(m[1]));
    const avgLine = stdout.match(/round-trip min\/avg\/max\/stddev = \d+(?:\.\d+)?\/(\d+(?:\.\d+)?)\/\d+(?:\.\d+)?\/\d+(?:\.\d+)? ms/);

    const average = avgLine
      ? Number(avgLine[1])
      : rtts.length
        ? rtts.reduce((sum, value) => sum + value, 0) / rtts.length
        : 0;

    return {
      host: target,
      rtts,
      average,
      min: rtts.length ? Math.min(...rtts) : 0,
      max: rtts.length ? Math.max(...rtts) : 0,
    };
  } catch (error: any) {
    // console.error(`Ping failed for ${target}: ${error.message}`);
    return null;
  }
}

type LatLong = { lat: number, long: number };

function getDistanceFromLatLonInKm(pt1: LatLong, pt2: LatLong) {
  const { lat: lat1, long: lon1 } = pt1;
  const { lat: lat2, long: lon2 } = pt2;
  var R = 6371; // Radius of the earth in km
  var dLat = deg2rad(lat2-lat1);  // deg2rad below
  var dLon = deg2rad(lon2-lon1); 
  var a = 
    Math.sin(dLat/2) * Math.sin(dLat/2) +
    Math.cos(deg2rad(lat1)) * Math.cos(deg2rad(lat2)) * 
    Math.sin(dLon/2) * Math.sin(dLon/2); 
  var c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a)); 
  var d = R * c; // Distance in km
  return d;
}

function deg2rad(deg: number) {
  return deg * (Math.PI/180)
}

function toMiles (km: number) {
  return km * 0.6213712;
}

const websites = [
  "https://www.naver.com",
  "www.linkedin.com", "www.bcm.edu",
  "https://www.ed.ac.uk/", "www.github.com",
  "https://adex.genyo.es/", "https://www.nvidia.com",
  "https://www.metapub.org", "https://www.beeminder.com",
  "https://www.uottawa.ca/en", "https://www.ebi.ac.uk/uniprot/index",
  "https://www.cern.ch", "https://www.baidu.com",
  "https://www.yandex.ru",
  "https://www.gov.uk", "https://www.example.com.au", "https://www.uct.ac.za"
]

async function getWebsiteLocation(host: string) {
  const ip = host ? await resolve4(host).then(ips => ips[0]) : "";
  const geoLoc = await fetch(`http://ip-api.com/json/${ip}`).then(response => response.json());

  const { lat, lon: long, country, city } = geoLoc;

  return {lat, long, city, country};
}

const printInfo = async (loc: {lat: number, long: number}, host: string, result: {average: number}) => {
  const { lat, long, city, country } = await getWebsiteLocation(host);
  let dis = getDistanceFromLatLonInKm(loc, { lat, long });
  let toMi = toMiles(dis);

  if(JUST_DATA) {
    // distance, rtt
    console.log(`${toMi.toFixed(3)}, ${result.average.toFixed(5)}`);
  } else {
    console.log(`\tLocation: ${city}, ${country}\n\tDistance: ${toMi.toFixed(3)}mi\n\tCoords: (${lat}, ${long})\n\tRTT: ${result.average.toFixed(5)}ms`);
  }
}

async function runPings() {
  // Example location: { lat: 40.4442, long: -79.9557 };
  const myLoc = await getWebsiteLocation("");
  console.log(`Location: (${myLoc.lat}, ${myLoc.long})`);
  for (let website of websites) {
    const host = getHostname(website);
    console.log(`${host}:`);
    const result = await pingHost(host, 15);
    if (result) {
      await printInfo(myLoc, host, result);
    } else {
      console.log(`Ping failed for ${host}, trying www.${host}`);
      const retry = "www." + host;
      const result = await pingHost(retry, 15);
      if (result)
        await printInfo(myLoc, retry, result);
    }
  }
}

runPings();