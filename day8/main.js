const fs = require('fs');
const rawData = fs.readFileSync("input.txt", 'utf-8').split(/\r?\n/);
const seed = rawData[0].split(": ")[1]
const passwordStart = +rawData[1].split(": ")[1]
const passwordLength = +rawData[2].split(": ")[1]

// We can know the string's length at a given step
// Let N be the step number: N(N+1)/2 + 5 is the string length at the given step
// Here I solved for the step "N"
const stepAtIndex = index => (-1 + Math.sqrt(1 + 8 * (index - seed.length + 1))) / 2;
const indexAtStep = step => (step * (step + 1)) / 2 + seed.length
const step = Math.ceil(stepAtIndex(passwordStart + passwordLength));
const maxLen = indexAtStep(step)

/*
This part below warrants an explanation...
We can't go forwards (memory limit), so instead we work backwards until we find the origin index
Due to the nature of this problem, we actually can do that

Variables:
  - sourceStart: First letter's index in the previous substring (one we will copy)
  - offset: The letter's offset inside the previous substring (AKA its index relative to the substr)
  - chunkLength: The length of the previous substring (step)
  - appendStart: The index of the first letter of the new chunk
  - targetIndex: The current index we are looking up, and are walking backward from

By observing, we can begin to see:
sourceStart + offset -> appendStart + (chunkLength - 1 - offset)

To undo that, set targetIndex equal to that new index, and solve for the offset (we want to get the original offset)
We are setting targetIndex equal to the latter since, thats the actual index we know
targetIndex = appendStart + (chunkLength - 1 - offset)
offset = chunkLength - 1 - (targetIndex - appendStart)

Now, we have the previousIndex = sourceStart + offset,
Plug offset back in:
previousIndex = sourceStart + chunkLength - 1 - (targetIndex - appendStart)

We can determine sourceStart, as it is step - 1 (since its zero indexed)
We can determine chunkLength aswell, since it is just step (observing)
targetIndex is also just the string length/max index at (step - 1)
So yeah it becomes trivial
*/

function calculatePassword(startOffset)
{
  const pwdStart = passwordStart + startOffset
  let password = ""
  for (let i = 0; i < passwordLength; i++)
  {
    let pos = pwdStart - 1 + i;
    while (pos >= seed.length)
    {
      const currentStep = Math.ceil(stepAtIndex(pos));
      const newStart = indexAtStep(currentStep - 1);
      const K = currentStep; // length of substring
      const M = currentStep - 1; // due to the fact its zero indexed
      pos = M + K - 1 - (pos - newStart);
    }
    password += seed[pos];
  }

  return password;
}

console.log('Part 1: ', calculatePassword(0))
console.log('Part 2: ', calculatePassword(100000000000000))