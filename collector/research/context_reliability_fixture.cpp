// Owned-process lab workload only; never collects security data or changes policy.
// Commands have fixed bounds; the supplied I/O descriptor is a private lab file.
#include <array>
#include <cerrno>
#include <csignal>
#include <cstdlib>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>
#include <fcntl.h>
#include <sys/prctl.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

namespace {
struct Child { pid_t pid; int control; };
std::vector<Child> children;
bool anchored(pid_t parent) {
    return ::prctl(PR_SET_PDEATHSIG, SIGTERM) == 0 && ::getppid() == parent;
}
bool clear() {
    bool ok = true;
    for (auto child : children) {
        if (child.control >= 0) ::close(child.control);
        if (::kill(child.pid, SIGTERM) < 0 && errno != ESRCH) ok = false;
        int status{}; pid_t result;
        do { result = ::waitpid(child.pid, &status, 0); } while (result < 0 && errno == EINTR);
        if (result != child.pid) ok = false;
    }
    children.clear(); return ok;
}
void chain(int count) {
    if (count > 0) {
        ::usleep(150000);
        const auto next = std::to_string(count - 1);
        ::execl("/proc/self/exe", "hids-owned-repeat", "--chain", next.c_str(), static_cast<char*>(nullptr));
        ::_exit(126);
    }
    ::execl("/usr/bin/sleep", "sleep", "60", static_cast<char*>(nullptr));
    ::_exit(126);
}
}

int main(int argc, char** argv) {
    if (::getuid() == 0 || ::getuid() != ::geteuid() ||
        ::prctl(PR_GET_NO_NEW_PRIVS, 0, 0, 0, 0) != 1) return 2;
    sigset_t empty;
    if (::sigemptyset(&empty) || ::sigprocmask(SIG_SETMASK, &empty, nullptr) ||
        std::signal(SIGTERM, SIG_DFL) == SIG_ERR || std::signal(SIGCHLD, SIG_DFL) == SIG_ERR) return 2;
    if (!anchored(::getppid()) || std::signal(SIGPIPE, SIG_IGN) == SIG_ERR) return 2;
    if (argc == 3 && std::string(argv[1]) == "--chain") {
        const std::string value(argv[2]);
        if (value.size() != 1 || value[0] < '0' || value[0] > '4') return 2;
        chain(value[0] - '0');
    }
    if (argc != 3 || std::string(argv[1]) != "--io-fd") return 2;
    const std::string descriptor(argv[2]);
    if (descriptor.empty() || descriptor.size() > 2 || descriptor.find_first_not_of("0123456789") != std::string::npos) return 2;
    const int io_fd = std::stoi(descriptor);
    if (io_fd < 3 || io_fd > 64) return 2;
    std::cout << "ready" << std::endl;
    std::array<char, 64> command_line{};
    while (std::cin.getline(command_line.data(), command_line.size())) {
        const std::string line(command_line.data());
        if (line == "quit") return clear() ? 0 : 2;
        if (line == "clear") {
            if (!clear()) return 2;
            std::cout << "[]" << std::endl; continue;
        }
        if (line == "release") {
            // Only held children implement this command. Pressure/rapid/repeat
            // workers must be cleared, never acknowledged as released.
            for (const auto& child : children) if (child.control < 0) return clear(), 2;
            for (auto& child : children) {
                const char command = 's';
                if (::write(child.control, &command, 1) != 1) return clear(), 2;
                ::close(child.control); child.control = -1;
            }
            std::cout << "[]" << std::endl; continue;
        }
        std::istringstream input(line); std::string kind, extra; int count{};
        if (!(input >> kind >> count) || (input >> extra) || count < 1 || count > 12 ||
            !children.empty() || (kind != "hold" && kind != "rapid" &&
            kind != "repeat" && kind != "cpu" && kind != "io") ||
            ((kind == "repeat" || kind == "cpu" || kind == "io") && count != 1)) return clear(), 2;
        if (kind == "io") {
            struct stat info{};
            const int flags = ::fcntl(io_fd, F_GETFL);
            if (::fstat(io_fd, &info) || !S_ISREG(info.st_mode) || info.st_uid != ::getuid() ||
                (info.st_mode & 0777) != 0600 || info.st_nlink != 1 || info.st_size != 8 * 1024 * 1024 ||
                flags < 0 || (flags & O_APPEND) || (flags & O_ACCMODE) != O_RDWR)
                return 2;
        }
        for (int n = 0; n < count; ++n) {
            int pipe[2]; if (::pipe2(pipe, O_CLOEXEC) < 0) return clear(), 2;
            const auto parent = ::getpid(); const auto pid = ::fork();
            if (pid < 0) { ::close(pipe[0]); ::close(pipe[1]); return clear(), 2; }
            if (pid == 0) {
                if (!anchored(parent)) ::_exit(125);
                ::close(pipe[1]);
                for (const auto& other : children) if (other.control >= 0) ::close(other.control);
                if (kind != "io") ::close(io_fd);
                if (kind != "hold") ::close(pipe[0]);
                if (kind == "rapid") {
                    ::execl("/usr/bin/true", "true", static_cast<char*>(nullptr)); ::_exit(126);
                }
                if (kind == "repeat") chain(4);
                if (kind == "cpu") {
                    volatile unsigned long value = 1;
                    for (;;) { for (unsigned i = 0; i < 50000; ++i) value = value * 1664525 + 1013904223; ::usleep(1000); }
                }
                if (kind == "io") {
                    const std::array<char, 65536> data{}; unsigned offset = 0;
                    for (;;) {
                        if (::pwrite(io_fd, data.data(), data.size(), offset) != static_cast<ssize_t>(data.size()) || ::fdatasync(io_fd)) ::_exit(126);
                        offset = (offset + data.size()) % (8 * 1024 * 1024); ::usleep(5000);
                    }
                }
                char command{}; ssize_t got;
                do { got = ::read(pipe[0], &command, 1); } while (got < 0 && errno == EINTR);
                ::close(pipe[0]);
                if (got == 1 && command == 's') {
                    ::execl("/usr/bin/sleep", "sleep", "60", static_cast<char*>(nullptr)); ::_exit(126);
                }
                ::_exit(got == 0 ? 0 : 127);
            }
            ::close(pipe[0]);
            if (kind != "hold") ::close(pipe[1]);
            children.push_back({pid, kind == "hold" ? pipe[1] : -1});
        }
        std::cout << '[';
        for (std::size_t i = 0; i < children.size(); ++i) std::cout << (i ? "," : "") << children[i].pid;
        std::cout << ']' << std::endl;
    }
    const bool valid_end = std::cin.eof();
    return clear() && valid_end ? 0 : 2;
}
