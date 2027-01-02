require "json"

module Store
  FILE = "items.json"

  def self.load
    return [] unless File.exist?(FILE)
    JSON.parse(File.read(FILE))
  end

  def self.save(items)
    File.write("#{FILE}.tmp", JSON.pretty_generate(items) + "\n")
    File.rename("#{FILE}.tmp", FILE)
  end
end
