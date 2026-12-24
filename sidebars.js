/**
 * Creating a sidebar enables you to:
 - create an ordered group of docs
 - render a sidebar for each doc of that group
 - provide next/previous navigation

 The sidebars can be generated from the filesystem, or explicitly defined here.

 Create as many sidebars as you want.
 */
// @ts-check

/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */

// Top-level entries are sections: always expanded, heading only, with an
// icon picked by the `sidebar-section--<icon>` class (see menu.scss).
const section = (label, icon, items) => ({
  type: "category",
  label,
  collapsible: false,
  className: `sidebar-section sidebar-section--${icon}`,
  items,
});

module.exports = {
  sidebar: [
    section("Get Started", "rocket", [
      { type: "doc", id: "introduction", label: "Introduction" },
      { type: "doc", id: "Quickstart", label: "Quickstart" },
      { type: "doc", id: "yml-builder", label: ".cirun.yml builder" },
    ]),
    section("Reference", "book", [
      { type: "doc", id: "reference/index", label: "Overview" },
      "reference/yaml",
      "reference/one-line",
      "reference/fallback-runners",
      "reference/unique-runner-labels",
      "reference/examples",
      "reference/developer-api",
      "reference/organization-runner-configuration",
      "reference/access-control",
      "reference/idle-runners",
      "reference/runner-cost",
    ]),
    section("Cloud", "cloud", [
      { type: "doc", id: "cloud/index", label: "Overview" },
      "cloud/aws",
      "cloud/azure",
      "cloud/do",
      "cloud/gcp",
      "cloud/openstack",
      "cloud/oracle",
      "cloud/vastai",
    ]),
    section("Caching", "database", [
      { type: "doc", id: "caching/index", label: "Overview" },
      "caching/aws",
      "caching/s3-compatible",
      "caching/performance",
      "caching/troubleshooting",
    ]),
    section("Runners", "server", [
      { type: "doc", id: "on-prem", label: "On-Prem" },
      { type: "doc", id: "custom-images/index", label: "Custom Images" },
      "custom-images/cloud-custom-images",
      "custom-images/arm-based-machines",
      { type: "doc", id: "os-platform/index", label: "OS Platform" },
      "os-platform/windows",
    ]),
    section("Legal", "shield", [
      { type: "doc", id: "privacy-policy", label: "Privacy" },
      { type: "doc", id: "terms-of-service", label: "Terms of Service" },
      { type: "doc", id: "security", label: "Security" },
    ]),
  ],
};
