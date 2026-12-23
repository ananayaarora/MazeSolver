#include <iostream>
#include <vector>
#include <queue>
#include <algorithm>
using namespace std;

struct Node {
    int x, y;
};

int main() {
    int n;
    cout << "Enter maze size: ";
    cin >> n;

    vector<vector<int>> maze(n, vector<int>(n));
    cout << "Enter maze (0=open, 1=wall):\n";
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            cin >> maze[i][j];

    if (maze[0][0] != 0 || maze[n-1][n-1] != 0) {
        cout << "No path: Start or End is blocked.\n";
        return 0;
    }

    vector<vector<bool>> visited(n, vector<bool>(n, false));
    vector<vector<Node>> parent(n, vector<Node>(n, {-1, -1}));

    queue<Node> q;
    q.push({0, 0});
    visited[0][0] = true;

    cout << "\n--- BFS Traversal ---\n";
    cout << "Starting BFS from (0,0)\n";

    int dx[4] = {-1, 1, 0, 0};
    int dy[4] = {0, 0, -1, 1};
    bool found = false;

    while (!q.empty()) {
        Node curr = q.front();
        q.pop();

        cout << "Processing node: (" << curr.x << ", " << curr.y << ")\n";

        if (curr.x == n - 1 && curr.y == n - 1) {
            found = true;
            break;
        }

        for (int i = 0; i < 4; i++) {
            int nx = curr.x + dx[i];
            int ny = curr.y + dy[i];

            if (nx >= 0 && ny >= 0 && nx < n && ny < n &&
                !visited[nx][ny] && maze[nx][ny] == 0) {

                visited[nx][ny] = true;
                parent[nx][ny] = curr;
                q.push({nx, ny});

                cout << "  Added to queue: (" << nx << ", " << ny << ")\n";
                cout << "  Parent of (" << nx << ", " << ny << ") is (" 
                     << curr.x << ", " << curr.y << ")\n";
            }
        }
    }

    if (!found) {
        cout << "\nNo path found!\n";
        return 0;
    }

    cout << "\n Before Backtracking (Parent Info) \n";
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            if (parent[i][j].x != -1)
                cout << "(" << i << "," << j << ") <- (" 
                     << parent[i][j].x << "," << parent[i][j].y << ")  ";
        }
        cout << "\n";
    }

    // Backtracking to reconstruct the path
    vector<Node> path;
    Node curr = {n - 1, n - 1};

    cout << "\nTracing path from end to start:\n";
    while (curr.x != -1 && curr.y != -1) {
        cout << "(" << curr.x << ", " << curr.y << ") ";
        path.push_back(curr);
        curr = parent[curr.x][curr.y];
    }

    cout << "\n\n Path before reversing (backtracked) \n";
    for (auto &p : path)
        cout << "(" << p.x << ", " << p.y << ") ";
    
    reverse(path.begin(), path.end());

    cout << "\n\n Final Path (after reversing) \n";
    for (auto &p : path)
        cout << "(" << p.x << ", " << p.y << ") ";
    
    cout << "\n\nPath found successfully!\n";

    return 0;
}
