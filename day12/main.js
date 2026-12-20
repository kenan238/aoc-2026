const fs = require('fs');
const lines = fs.readFileSync('input.txt', 'utf-8')
  .replaceAll('\r\n', '\n').split('\n');

const rooms = {};

for (let i = 0; i < lines.length; i++)
{
  // theyre calling it the most atrocious parse ever
  // not enough brainpower to conjure up regex sorry
  // used it all up on day 11
  const roomName = lines[i].replaceAll('"', '').replace('Room ', '').replace(':', '');

  i += 2; // align

  let recurseBoard = [];
  while (i < lines.length && lines[i].length > 3)
    recurseBoard.push([...lines[i++]]);

  i++; // align

  let mundaneBoard = [];
  while (i < lines.length && lines[i].length > 3)
    mundaneBoard.push([...lines[i++]]);

  rooms[roomName] = {
    recurse: recurseBoard,
    mundane: mundaneBoard
  }

  i ++;
}

// part 1 TBD