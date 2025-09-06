import { type RouteConfig, index, route } from "@react-router/dev/routes";

export default [
  index("routes/home.tsx"),                 // /
  route("/automation", "routes/automation.tsx"), // /automation
  route("/files", "routes/files.tsx"), // important links
  route("/cancellation", "routes/cancellation.tsx"), //cancelation request
  route("/about", "routes/about.tsx"),           // /about
  route("/contact", "routes/contact.tsx"),       // /contact
] satisfies RouteConfig;
