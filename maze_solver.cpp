// BFS maze solver. Reads maze from "maze.txt" and writes "path.txt".
#include <iostream>
#include <vector>
#include <queue>
#include <fstream>
#include <algorithm>
using namespace std;

struct Node {
    int x, y;
};

int main() {
    ifstream input("maze.txt");
    if (!input.is_open()) {
        cout << "Error: maze.txt not found!" << endl;
        return 0;
    }

    int n;
    input >> n;
    if (!input) {
        cout << "Error: invalid maze.txt format (missing size)" << endl;
        return 0;
    }

    vector<vector<int>> maze(n, vector<int>(n));
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            input >> maze[i][j];
            if (!input) {
                cout << "Error: invalid maze data in maze.txt" << endl;
                return 0;
            }
        }
    }
    input.close();

    vector<vector<bool>> visited(n, vector<bool>(n, false));
    vector<vector<Node>> parent(n, vector<Node>(n, {-1, -1}));

    // If start or end is wall, immediate no path
    if (maze[0][0] != 0 || maze[n-1][n-1] != 0) {
        ofstream file("path.txt");
        file << "No path found!" << endl;
        file.close();
        cout << "No path found (start or end blocked)." << endl;
        return 0;
    }

    queue<Node> q;
    q.push({0, 0});
    visited[0][0] = true;

    int dx[4] = {-1, 1, 0, 0};
    int dy[4] = {0, 0, -1, 1};

    bool found = false;

    while (!q.empty()) {
        Node curr = q.front();
        q.pop();

        if (curr.x == n - 1 && curr.y == n - 1) {
            found = true;
            break;
        }

        for (int i = 0; i < 4; i++) {
            int nx = curr.x + dx[i];
            int ny = curr.y + dy[i];

            if (nx >= 0 && ny >= 0 && nx < n && ny < n && !visited[nx][ny] && maze[nx][ny] == 0) {
                visited[nx][ny] = true;
                parent[nx][ny] = curr;
                q.push({nx, ny});
            }
        }
    }

    ofstream file("path.txt");
    if (!found) {
        file << "No path found!" << endl;
        file.close();
        cout << "No path found!" << endl;
        return 0;
    }

    // Reconstruct path from end to start
    vector<Node> path;
    Node curr = {n - 1, n - 1};
    while (curr.x != -1 && curr.y != -1) {
        path.push_back(curr);
        curr = parent[curr.x][curr.y];
    }

    reverse(path.begin(), path.end());

    file << "Path coordinates (x y):" << endl;
    for (size_t i = 0; i < path.size(); i++) {
        file << path[i].x << " " << path[i].y << "\n";
    }
    file.close();

    cout << "Path found! Saved to path.txt" << endl;
    return 0;
}
