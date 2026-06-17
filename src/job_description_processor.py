TECHNICAL_KEYWORDS = [
    "swift",
    "objective-c",
    "uikit",
    "swiftui",
    "combine",
    "async/await",
    "xcode",
    "core data",
    "xctest",
    "fastlane",
    "circleci",
    "testflight",
    "sentry",
    "datadog",
    "firebase",
    "cloudflare",
    "json",
    "api",
    "rest",
    "json:api",
    "shopify",
    "coordinator",
    "appcontroller",
    "viewmodel",
    "view controller",
    "services",
    "data managers",
    "python",
    "java",
    "golang",
    "go",
    "backend",
    "microservices",
    "distributed",
    "architecture",
    "databases",
    "database",
    "sql",
    "nosql",
    "testing",
    "observability",
    "metrics",
    "logs",
    "security",
    "performance",
    "ci/cd",
    "code review",
    "refactor",
    "automation",
    "unit tests",
    "debugging",
    "memory",
    "battery",
    "accessibility",
    "analytics",
    "feature flags",
    "ai",
    "agents",
    "prompts",
    "evals",
    "guardrails",
        "full stack",
    "full-stack",
    "frontend",
    "front end",
    "backend",
    "back end",
    "typescript",
    "javascript",
    "react",
    "ios",
    "android",
    "mobile",
    "aws",
    "ecs",
    "dynamodb",
    "lambda",
    "sqs",
    "step functions",
    "algorithms",
    "data structures",
    "distributed computing",
    "cs concepts",
    "safety",
    "moderation",
    "tos enforcement",
    "bans",
    "timeouts",
    "automod",
    "suspicious users",
    "data",
    "infra",
    "infrastructure",
    "documentation",
    "software development cycle",
]


RELEVANT_SECTION_KEYWORDS = [
    "responsibilities",
    "what you'll own",
    "key responsibilities",
    "required qualifications",
    "requirements",
    "about you",
    "preferred",
    "nice to have",
    "qué buscamos",
    "responsable de",
    "requisitos",
    "experiencia",
    "desarrollar",
    "diseñar",
    "mantener",
    "implementar",
    "implement",
    "design",
    "build",
    "maintain",
    "test",
    "debug",
    "triage",
    "monitor",
    "mentor",
    "collaborate",
]


NOISE_KEYWORDS = [
    "benefits",
    "compensation",
    "salary",
    "equity",
    "medical",
    "dental",
    "vision",
    "paid time off",
    "vacations",
    "holidays",
    "equal opportunity",
    "diversity",
    "inclusive",
    "privacy policy",
    "reasonable accommodation",
    "maternity",
    "parental",
    "life insurance",
    "meal voucher",
    "remote for candidates",
    "what's in it for you",
    "our benefits",
    "more about",
    "modalidad",
    "site",
]


def clean_line(line: str) -> str:
    """
    Cleans a single line from a job description.
    """

    return (
        line.strip()
        .replace("•", "-")
        .replace("–", "-")
        .replace("—", "-")
    )


def is_noise_line(line: str) -> bool:
    """
    Returns True when the line is probably not useful
    for technical interview question generation.
    """

    lower_line = line.lower()

    return any(keyword in lower_line for keyword in NOISE_KEYWORDS)


def is_relevant_line(line: str) -> bool:
    """
    Returns True when the line contains technical or responsibility-related content.
    """

    lower_line = line.lower()

    has_technical_keyword = any(
        keyword in lower_line for keyword in TECHNICAL_KEYWORDS
    )

    has_relevant_section_keyword = any(
        keyword in lower_line for keyword in RELEVANT_SECTION_KEYWORDS
    )

    return has_technical_keyword or has_relevant_section_keyword


def detect_role_hint(user_input: str) -> str:
    """
    Tries to infer a simple role hint from the user input.
    This helps the LLM when the user pasted a long job description.
    """

    lower_input = user_input.lower()

    if "ios" in lower_input:
        if "junior" in lower_input:
            return "Junior iOS Developer"
        if "senior" in lower_input or "ai-first" in lower_input:
            return "Senior iOS Developer"
        return "iOS Developer"

    if "backend" in lower_input or "microservices" in lower_input:
        return "Backend Software Developer"

    if "frontend" in lower_input or "react" in lower_input:
        return "Frontend Developer"

    if "full stack" in lower_input or "full-stack" in lower_input:
        return "Full Stack Developer"

    return "Software Developer"


def extract_relevant_context(user_input: str) -> str:
    """
    Extracts the most useful technical lines from the user's input.

    If the extraction finds nothing, it returns the original input.
    """

    lines = user_input.splitlines()
    relevant_lines = []

    for line in lines:
        cleaned_line = clean_line(line)

        if not cleaned_line:
            continue

        if is_noise_line(cleaned_line):
            continue

        if is_relevant_line(cleaned_line):
            relevant_lines.append(cleaned_line)

    if not relevant_lines:
        return user_input.strip()

    return "\n".join(relevant_lines[:50])


def build_clean_interview_context(user_input: str) -> str:
    """
    Builds a cleaner and more structured context before sending it to Ollama.
    """

    role_hint = detect_role_hint(user_input)
    relevant_context = extract_relevant_context(user_input)

    return f"""
Target role inferred:
{role_hint}

Relevant technical context:
{relevant_context}

If the relevant technical context is short, infer reasonable technical topics from the target role.

For Full Stack roles, consider:
- Frontend fundamentals
- Backend fundamentals
- APIs
- Databases
- Distributed systems
- Cloud services
- Testing
- Debugging
- Product engineering

For iOS roles, consider:
- Swift
- UIKit
- SwiftUI
- Networking
- Memory management
- Concurrency
- Testing
- Debugging
- App architecture

For Backend roles, consider:
- APIs
- Databases
- Microservices
- Distributed systems
- Security
- Observability
- Testing
- Performance

Instruction:
Generate questions only from technical responsibilities, required skills, tools, architecture, testing, debugging, observability, security, and engineering workflow.
Ignore benefits, salary, company culture, legal text, and location details.
""".strip()