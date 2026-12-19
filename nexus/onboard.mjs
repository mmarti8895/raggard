import { onboard } from "./agents/onboarding.mjs";

export function main(args) {
  try {
    console.log(JSON.stringify(onboard(args), null, 2));
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}

main(process.argv.slice(2));
