// I hated every single part of this solution
// I hate C++ too
// Damn it

#include <iostream>
#include <fstream>
#include <string>
#include <map>
#include <vector>
#include <sstream>
#include <algorithm>
#include <utility>
#include <queue>
#include <tuple>

class Point
{
public:
  int x;
  int y;

  bool operator<(const Point& other) const 
  {
    return std::tie(x, y) < std::tie(other.x, other.y);
  }
};

static std::map<std::string, std::vector<std::string>> graph {};
static std::map<std::string, Point> positions {};

static void setPosition(std::string node, const int x, const int y)
{
  auto& position = positions[node];
  position.x = x;
  position.y = y;
}

static void flipVector(int& xDir, int& yDir)
{
  std::swap(xDir, yDir);
  yDir = -yDir;
}

static std::string findCommonNeighbor(const std::string& node1, const std::string& node2, const std::string& exclusion)
{
  const auto& neighbors1 = graph[node1];
  const auto& neighbors2 = graph[node2];

  for (const std::string& value : neighbors1)
  {
    if (value == exclusion)
      continue;
    if (std::find(neighbors2.begin(), neighbors2.end(), value) != neighbors2.end())
      return value;
  }

  return "";
}

static void cleanupNeighbors(std::vector<std::string>& neighbors)
{
  for (size_t i = 0; i < neighbors.size(); i++)
  {
    if (graph.find(neighbors[i]) == graph.end())
    {
      neighbors.erase(neighbors.begin() + i);
      i--;
    }
  }
}

static std::string findNeighborAlongEdge(const std::vector<std::string>& neighbors, const std::string& exclusion, const std::string& exclusion2 = "")
{
  for (size_t i = 0; i < neighbors.size(); i++)
  {
    std::string neighbor = neighbors[i];
    auto& neighborNeighbors = graph[neighbor];
    cleanupNeighbors(neighborNeighbors);
    if (neighbor == exclusion || neighbor == exclusion2 || neighborNeighbors.size() > 3)
      continue;

    return neighbor;
  }

  return "";
}

static std::string findImmediateCorner()
{
  std::string immediateCorner;
  for (auto& [key, value] : graph)
  {
    cleanupNeighbors(value);
    if (value.size() <= 2)
    {
      immediateCorner = key;
      break;
    }
  }

  return immediateCorner;
}

int main()
{
  std::ifstream file("input.txt");
  if (!file.is_open())
    return 1;

  std::string line;
  while (std::getline(file, line))
  {
    // CRLF greatness
    if (!line.empty() && line.back() == '\r')
      line.pop_back();
    if (line.empty())
      continue;

    size_t dash = line.find('-');
    if (dash == std::string::npos)
      continue;

    std::string node = line.substr(0, dash);
    std::string connsRaw = line.substr(dash + 1);

    // language does not have split :D
    std::string token;
    std::stringstream ss(connsRaw);

    while (std::getline(ss, token, ','))
    {
      if (token.empty())
        continue;
      graph[node].push_back(token);
      graph[token].push_back(node);
    }
  }

  // find an immediate corner
  std::string immediateCorner = findImmediateCorner();

  if (immediateCorner.empty())
  {
    std::cerr << "Cannot find an immediate corner." << std::endl;
    return 1;
  }

  // Travel along the diagonal of the grid
  std::string corner = immediateCorner;
  std::vector<std::string> travelPath;
  std::string exclusions[2] = { "", "" };
  while (true)
  {
    travelPath.push_back(corner);
    //std::cout << "At: " << corner << std::endl;
    auto neighbors = graph[corner];
    std::string usableNeighbors[2] = { "", "" };
    size_t neighborsPtr = 0;
    for (size_t i = 0; i < neighbors.size(); i++)
    {
      const std::string& neighbor = neighbors[i];
      if (neighbor != exclusions[0] && neighbor != exclusions[1])
      {
        if (neighborsPtr >= 2)
        {
          std::cerr << "Too many usable neighbors!!\n";
          return 1;
        }
        usableNeighbors[neighborsPtr++] = neighbor;
      }
    }

    if (neighborsPtr == 0)
    {
      // no usable neighbors found, we're at the rear end
      break;
    }

    std::string common = findCommonNeighbor(usableNeighbors[0], usableNeighbors[1], corner);
    if (common.empty())
    {
      std::cerr << "Invalid graph, no common neighbor found" << std::endl;
      return 1;
    }

    exclusions[0] = usableNeighbors[0];
    exclusions[1] = usableNeighbors[1];
    //std::cout << "Exclusions now: " << exclusions[0] << " " << exclusions[1] << std::endl;
    //std::cout << "New corner: " << common << std::endl;

    corner = common;
  }

  const std::string& middle = travelPath[travelPath.size() / 2];

  std::cout << "Part 1: " << middle << std::endl;
  std::cout << "Side length: " << travelPath.size() << std::endl;

  // Part 2 setup
  const auto originalGraph = graph;
  int xDir = -1;
  int yDir = 0;
  std::string thirdNodeInPrevLayer = "";

  for (int layer = 0; !graph.empty(); layer++)
  {
    // clean up dead neighbors from previously peeled layers
    for (auto& [k, v] : graph)
      cleanupNeighbors(v);

    std::string layerStart = travelPath[layer];
    std::string rootNode = layerStart;
    std::string previousNode = "";
    std::string thirdNodeInThisLayer = "";
    std::vector<std::string> currentLayerNodes;

    int x = layer;
    int y = layer;

    if (graph.size() == 1)
    {
      setPosition(layerStart, x, y);
      break;
    }

    int step = 0;
    while (true)
    {
      if (step == 2)
        thirdNodeInThisLayer = rootNode;

      currentLayerNodes.push_back(rootNode);
      const auto& neighbors = graph[rootNode];

      std::string nextNeighbor = "";
      if (step == 0 && layer > 0)
      {
        // pick the neighbor wired to (layer - 1, layer + 1)
        const auto& prevAdj = originalGraph.at(thirdNodeInPrevLayer);
        for (const auto& candidate : neighbors)
        {
          if (std::find(prevAdj.begin(), prevAdj.end(), candidate) != prevAdj.end())
          {
            nextNeighbor = candidate;
            break;
          }
        }
      }
      else
      {
        nextNeighbor = findNeighborAlongEdge(neighbors, previousNode);
      }

      if (nextNeighbor.empty())
      {
        std::cerr << "Expected a proper next neighbor, this edge is invalid" << std::endl;
        return 1;
      }

      if (step == 0)
        setPosition(rootNode, x, y);
      else
        setPosition(rootNode, x += xDir, y += yDir);

      if (neighbors.size() == 2)
        flipVector(xDir, yDir);

      previousNode = rootNode;
      rootNode = nextNeighbor;
      step++;

      if (rootNode == layerStart)
      {
        for (const auto& n : currentLayerNodes)
          graph.erase(n); // peel the entire ring at once
        break;
      }
    }

    thirdNodeInPrevLayer = thirdNodeInThisLayer;
  }

  // Can you tell I'm tired?
  Point target1 = { 47, 30 };
  Point target2 = { 29, 59 };
  Point target3 = { 56, 35 };

  Point local1 = positions["1"];
  Point local2 = positions["2"];
  Point local3 = positions["3"];
  Point local2026 = positions["2026"];

  // local basis vectors from node 1 to 2 and 1 to 3
  long long ux = local2.x - local1.x, uy = local2.y - local1.y;
  long long vx = local3.x - local1.x, vy = local3.y - local1.y;

  // target basis vectors from node 1 to 2 and 1 to 3
  long long tux = target2.x - target1.x, tuy = target2.y - target1.y;
  long long tvx = target3.x - target1.x, tvy = target3.y - target1.y;

  // offset of node 2026 from node 1 in local coords
  long long wx = local2026.x - local1.x, wy = local2026.y - local1.y;

  // solve a*u + b*v = w via 2x2 determinant
  long long det = ux * vy - uy * vx;
  long long numA = wx * vy - wy * vx;
  long long numB = ux * wy - uy * wx;

  long long ansX = target1.x + (numA * tux + numB * tvx) / det;
  long long ansY = target1.y + (numA * tuy + numB * tvy) / det;

  std::cout << "Part 2: " << ansX << "," << ansY << std::endl;

  return 0;
}